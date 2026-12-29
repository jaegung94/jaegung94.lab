[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 입금 감지 (Deposit Detection) 가이드

## 1. 개요

거래소 입금 감지는 사용자가 블록체인 주소로 전송한 자산을 인식하고 내부 계정에 반영하는 핵심 프로세스.
ETH 직접 전송과 ERC-20 토큰 전송은 감지 방법이 완전히 다르므로 각각 별도 로직 구현 필요.
Chain Reorg로 인해 확정된 입금이 취소될 수 있어, 충분한 Confirmation 후 처리 + Reorg 감지 로직이 필수.

---

## 2. 개념 설명

### 2.1 ETH 입금 감지

```
TX 구조 (ETH 전송):
  from:  사용자 EOA 주소
  to:    거래소 입금 주소  ← 이 주소가 내 것인지 확인
  value: 전송 ETH 금액 (Wei 단위)
```

**감지 방법**: `block.transactions[].to`를 스캔하여 내 입금 주소 목록과 대조.

### 2.2 ERC-20 입금 감지 (핵심 차이점)

```
TX 구조 (ERC-20 전송):
  from:  사용자 EOA 주소
  to:    토큰 컨트랙트 주소 (USDT, USDC 등)  ← 여기는 내 주소가 아님!
  data:  transfer(address to, uint256 value) 함수 콜 데이터

이벤트 로그 (receipts):
  address: 토큰 컨트랙트 주소
  topics[0]: Transfer(address,address,uint256) 시그니처
  topics[1]: from address  ← 발신자
  topics[2]: to address    ← 수신자 (여기서 내 입금 주소 확인)
  data:      전송 금액 (raw, decimals 처리 필요)
```

> ⚠️ WARNING: TX의 `to` 주소만 보면 ERC-20 입금을 놓침. 반드시 이벤트 로그 파싱 필요.

### 2.3 Bitcoin UTXO 입금 감지

```
입금 감지 흐름:
  1. 새 블록 감지
  2. listsinceblock으로 내 주소 수신 TX 조회
  3. confirmations 수 확인
  4. 임계값 이상이면 입금 처리
```

### 2.4 Confirmation 정책

| 체인 | 권장 Confirmation | 대기 시간 | 이유 |
|------|-----------------|-----------|------|
| Bitcoin | 3~6 블록 | 30~60분 | 확률적 Finality, 대형 금액은 6 |
| Ethereum | 12~20 블록 | 2~4분 | Finalized(2 epoch) 대기 타협 |
| ERC-20 토큰 | 12~20 블록 | 2~4분 | ETH와 동일 |
| Tron | 20 블록 | ~60초 | SR 집중화 위험 |

### 2.5 Chain Reorg 대응

```
정상 상황:
  Block 100 → Block 101 → Block 102(입금 포함) → Block 103 → Block 104
                                    ✓ 입금 확정 처리

Reorg 발생:
  Block 100 → Block 101 → Block 102(입금 포함) → 교체됨
                                    ↘ Block 102'(입금 없음) → Block 103' → Block 104'
                                    ⚠️ 이미 처리한 입금 취소 필요
```

**대응 전략**:
1. 처리 전 충분한 Confirmation 대기
2. 처리된 블록 해시를 DB에 기록
3. 주기적으로 블록 해시 재확인 → 변경 시 Reorg 알림
4. 금액 크면 `finalized` 블록 태그 사용

---

## 3. 실습 / 코드 예제

### 3.1 ETH 입금 감지

```python
from web3 import Web3
import time

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# 모니터링할 입금 주소 목록 (checksum 형식으로 저장)
DEPOSIT_ADDRESSES = {
    Web3.to_checksum_address("0xUserA..."): "user_001",
    Web3.to_checksum_address("0xUserB..."): "user_002",
}

CONFIRMATION_THRESHOLD = 12

def process_eth_deposits(block_number: int):
    current_block = w3.eth.block_number
    block = w3.eth.get_block(block_number, full_transactions=True)

    for tx in block.transactions:
        to_addr = tx.get("to")
        if not to_addr:
            continue  # 컨트랙트 배포 TX 스킵

        to_addr = Web3.to_checksum_address(to_addr)
        if to_addr not in DEPOSIT_ADDRESSES:
            continue

        confirmations = current_block - block_number + 1
        amount_eth = w3.from_wei(tx["value"], "ether")

        if tx["value"] == 0:
            continue  # 가스비만 발생한 TX (ERC-20 전송 등) 스킵

        print(f"[ETH 입금] "
              f"user={DEPOSIT_ADDRESSES[to_addr]} | "
              f"amount={amount_eth:.6f} ETH | "
              f"confirmations={confirmations}/{CONFIRMATION_THRESHOLD} | "
              f"pending={confirmations < CONFIRMATION_THRESHOLD} | "
              f"tx={tx['hash'].hex()[:16]}...")

last_block = w3.eth.block_number - 1
while True:
    current = w3.eth.block_number
    for bn in range(last_block + 1, current + 1):
        process_eth_deposits(bn)
    last_block = current
    time.sleep(5)
```

### 3.2 ERC-20 입금 감지

```python
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# Transfer 이벤트 시그니처 (Keccak-256)
TRANSFER_SIG = w3.keccak(text="Transfer(address,address,uint256)").hex()

# 감시할 토큰 컨트랙트
TOKENS = {
    Web3.to_checksum_address("0xdAC17F958D2ee523a2206206994597C13D831ec7"): ("USDT", 6),
    Web3.to_checksum_address("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"): ("USDC", 6),
}

DEPOSIT_ADDRESSES = {
    Web3.to_checksum_address("0xUserA...").lower(): "user_001",
    Web3.to_checksum_address("0xUserB...").lower(): "user_002",
}

def scan_erc20_deposits(from_block: int, to_block: int):
    logs = w3.eth.get_logs({
        "fromBlock": from_block,
        "toBlock": to_block,
        "address": list(TOKENS.keys()),      # 감시할 토큰 컨트랙트만
        "topics": [TRANSFER_SIG],            # Transfer 이벤트만
    })

    for log in logs:
        contract_addr = Web3.to_checksum_address(log["address"])
        token_name, decimals = TOKENS[contract_addr]

        # topics[2] = to address (수신자)
        to_address = "0x" + log["topics"][2].hex()[-40:]

        if to_address.lower() not in DEPOSIT_ADDRESSES:
            continue

        amount_raw = int(log["data"].hex(), 16)
        amount = amount_raw / (10 ** decimals)

        print(f"[ERC-20 입금] "
              f"user={DEPOSIT_ADDRESSES[to_address.lower()]} | "
              f"token={token_name} | "
              f"amount={amount:.2f} | "
              f"tx={log['transactionHash'].hex()[:16]}...")

# 사용
scan_erc20_deposits(from_block=21000000, to_block=21000100)
```

### 3.3 Bitcoin 입금 감지

```python
import subprocess
import json
import time

def bitcoin_rpc(method: str, *params) -> dict:
    result = subprocess.run(
        ["bitcoin-cli", f"-rpcuser=<USER>", f"-rpcpassword=<PASS>",
         "-rpcport=18332", method, *[str(p) for p in params]],
        capture_output=True, text=True
    )
    return json.loads(result.stdout)

DEPOSIT_ADDRESSES = {"tb1q...": "user_001"}  # 테스트넷 주소
CONFIRMATION_THRESHOLD = 3

last_block_hash = bitcoin_rpc("getbestblockhash")

while True:
    result = bitcoin_rpc("listsinceblock", last_block_hash)
    for tx in result.get("transactions", []):
        if tx["category"] != "receive":
            continue
        if tx["address"] not in DEPOSIT_ADDRESSES:
            continue
        if tx["confirmations"] < CONFIRMATION_THRESHOLD:
            continue

        print(f"[BTC 입금 확정] "
              f"user={DEPOSIT_ADDRESSES[tx['address']]} | "
              f"amount={tx['amount']} BTC | "
              f"confirmations={tx['confirmations']} | "
              f"txid={tx['txid'][:16]}...")

    last_block_hash = result["lastblock"]
    time.sleep(60)
```

---

## 4. 트러블슈팅

### ERC-20 입금 이벤트 로그 파싱 실패

**증상**
- `log['data']` 파싱 시 `IndexError` 또는 금액이 이상한 값

**원인**
- 일부 오래된 ERC-20 컨트랙트는 비표준 이벤트 구조 사용
- USDT는 `transfer()` 반환값이 없음 (표준 ERC-20 가정 금지)

**해결 방법**
```python
# 안전한 data 파싱
try:
    amount_raw = int(log["data"].hex(), 16)
    amount = amount_raw / (10 ** decimals)
except (ValueError, IndexError):
    print(f"비표준 ERC-20 이벤트: {log['address']}")
    continue
```

---

### Reorg로 인한 입금 이중 처리

**증상**
- 이미 처리한 TX가 Reorg 후 사라짐 → 입금 환불 요청 발생

**원인**
- Confirmation 수 부족 또는 Reorg 감지 로직 없음

**해결 방법**
```python
# 처리 시 블록 해시 함께 저장
deposit_record = {
    "tx_hash": tx["hash"].hex(),
    "block_number": block_number,
    "block_hash": w3.eth.get_block(block_number)["hash"].hex(),
    "amount": amount,
    "status": "pending",
}

# 정기적으로 블록 해시 재확인
def verify_deposit(record):
    current_hash = w3.eth.get_block(record["block_number"])["hash"].hex()
    if current_hash != record["block_hash"]:
        print(f"⚠️  REORG: 블록 {record['block_number']} 해시 변경 → 입금 재검토 필요")
        return False
    return True
```

---

### Bitcoin `listsinceblock` 누락

**증상**
- 일부 입금이 `listsinceblock`에 나타나지 않음

**원인**
- 해당 주소가 Bitcoin Core 내부 지갑에 등록되지 않음

**해결 방법**
```bash
# 주소를 watch-only로 지갑에 등록
bitcoin-cli importaddress <ADDRESS> "" false  # 마지막 false: rescan 없음
# 처음 등록 시 rescan 필요하면:
bitcoin-cli importaddress <ADDRESS> "" true
```

---

## 5. 모니터링 및 확인

### 5.1 입금 파이프라인 헬스 체크

```bash
# Ethereum: 최신 블록 확인 (지연 없이 증가 중인지)
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' \
  http://localhost:8545 | jq -r '.result' | xargs printf '%d\n'

# Bitcoin: 마지막 처리 블록 높이 확인
bitcoin-cli getblockcount
```

### 5.2 Prometheus 알림: 입금 지연

```yaml
groups:
  - name: deposit_monitoring
    rules:
      - alert: DepositScannerLag
        expr: time() - deposit_last_scan_timestamp > 120
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "입금 스캐너 2분 이상 미실행"

      - alert: EthereumBlockLag
        expr: eth_chain_head_block - deposit_scanner_last_block > 10
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "입금 스캐너가 최신 블록에서 {{ $value }}블록 뒤처짐"
```

---

## 참고 자료

- [Ethereum JSON-RPC eth_getLogs](https://docs.alchemy.com/reference/eth-getlogs)
- [Bitcoin RPC listsinceblock](https://developer.bitcoin.org/reference/rpc/listsinceblock.html)
- 관련 문서: `docs/tokens-and-defi/erc20-guide.md`
- 관련 문서: `docs/blockchain-basics/consensus-mechanisms.md`
- 관련 문서: `docs/exchange-ops/withdrawal-management.md`
