[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 트랜잭션 라이프사이클 가이드

## 1. 개요

블록체인 트랜잭션은 생성 → 서명 → 브로드캐스트 → Mempool 대기 → 블록 포함 → 확정의 단계를 거침.
체인마다 단계별 동작 방식이 달라 거래소 입금/출금 처리에 직접 영향을 줌.
특히 Mempool 정체, Nonce 충돌, Reorg 가능성 등은 거래소 운영 이슈로 직결됨.

---

## 2. 개념 설명

### 2.1 Ethereum 트랜잭션 라이프사이클

```
[1] 트랜잭션 생성
    사용자/거래소가 TX 데이터 구성:
    {from, to, value, nonce, gasLimit, maxFeePerGas, maxPriorityFeePerGas, data}

[2] 서명 (Sign)
    개인키(또는 KMS)로 ECDSA 서명 → rawTransaction 생성

[3] 브로드캐스트 (Broadcast)
    eth_sendRawTransaction → P2P 네트워크로 전파

[4] Mempool (Transaction Pool)
    전파된 TX는 각 노드의 txpool에서 대기
    baseFee 이상의 maxFeePerGas 조건 충족 필요

[5] 블록 포함 (Mining/Validation)
    검증자가 TX를 선택 → 블록에 포함
    우선순위: priorityFee(팁) 높은 순

[6] 확정 (Confirmation)
    블록 위에 블록이 쌓일수록 Reorg 가능성 감소
    Finalized 상태 = 되돌리기 불가능
```

### 2.2 Bitcoin 트랜잭션 라이프사이클

```
[1] UTXO 선택 (Coin Selection)
    소비할 UTXO 선택 + 수신자 주소 + 잔돈 주소

[2] 서명
    각 input UTXO에 대해 개인키로 서명

[3] 브로드캐스트
    sendrawtransaction → P2P 전파

[4] Mempool
    mempool에서 대기 (수수료 높은 순으로 채굴자 선택)

[5] 블록 포함
    채굴자가 merkle tree에 포함 → 블록 채굴

[6] Confirmation
    6 블록 후 사실상 되돌리기 불가능 (확률적 Finality)
```

### 2.3 Mempool 정체와 가스비

```
네트워크 혼잡 시:
  baseFee 급등 → maxFeePerGas < 현재 baseFee인 TX는 처리 불가
  → TX가 txpool에서 무기한 대기 (Stuck TX)

EIP-1559 대응:
  maxFeePerGas = 현재 baseFee × 1.5  (여유 있게 설정)
  maxPriorityFeePerGas = 1~5 Gwei    (빠른 처리 원하면 높게)
```

### 2.4 Nonce와 TX 순서

Ethereum의 Nonce는 계정 단위의 단조 증가 카운터. TX는 Nonce 순서대로 처리됨.

```
Nonce 0 처리됨 → Nonce 1 처리됨 → Nonce 2 대기 중(stuck)
                                             ↓
                              Nonce 3는 Nonce 2가 처리되기 전까지 실행 불가
```

**거래소 Nonce 관리**: 출금 서버에서 원자적(atomic) Nonce 할당 필요. 동시 출금 처리 시 Nonce 충돌 방지.

### 2.5 Bitcoin vs Ethereum 라이프사이클 비교

| 단계 | Bitcoin | Ethereum |
|------|---------|----------|
| 서명 단위 | UTXO별 | TX 전체 |
| Nonce | 없음 (UTXO로 중복 방지) | 있음 (순서 보장) |
| 수수료 결정 | sat/vByte (크기 기반) | gas × (baseFee + priorityFee) |
| Mempool 관리 | Bitcoin Core txpool | Geth txpool |
| Stuck TX 해결 | UTXO 재사용 안 함 → 새 TX | 같은 Nonce로 높은 가스비 재전송 |
| Finality | 확률적 (6 블록) | 명시적 (~12.8분) |

---

## 3. 실습 / 코드 예제

### 3.1 Ethereum TX 상태 추적

```python
from web3 import Web3
import time

w3 = Web3(Web3.HTTPProvider("<RPC_URL>"))

def track_transaction(tx_hash: str, confirmations_needed: int = 12) -> dict:
    """TX 해시로 상태 추적"""
    while True:
        # 영수증 조회 (블록 포함 전: None 반환)
        receipt = w3.eth.get_transaction_receipt(tx_hash)

        if receipt is None:
            # Mempool에 있거나 아직 전파 안 됨
            tx = w3.eth.get_transaction(tx_hash)
            if tx is None:
                return {"status": "not_found"}
            print(f"[PENDING] txpool 대기 중... gasPrice: {w3.from_wei(tx.get('maxFeePerGas', 0), 'gwei')} Gwei")
        else:
            current_block = w3.eth.block_number
            tx_block = receipt["blockNumber"]
            confirmations = current_block - tx_block + 1

            if receipt["status"] == 0:
                return {"status": "failed", "tx_hash": tx_hash}

            if confirmations >= confirmations_needed:
                return {
                    "status": "confirmed",
                    "tx_hash": tx_hash,
                    "block": tx_block,
                    "confirmations": confirmations,
                    "gas_used": receipt["gasUsed"],
                }
            else:
                print(f"[CONFIRMING] {confirmations}/{confirmations_needed} 블록 확인 중...")

        time.sleep(5)

result = track_transaction("<TX_HASH>")
print(result)
```

### 3.2 Stuck TX 해결 (Nonce Override)

```python
# 방법: 동일 Nonce에 더 높은 가스비로 TX 재전송 (기존 TX 교체)
nonce = w3.eth.get_transaction_count("<HOT_WALLET_ADDRESS>", "latest")
stuck_nonce = nonce - 1  # 마지막 처리 안 된 TX의 Nonce

# 현재 baseFee 조회
base_fee = w3.eth.get_block("latest")["baseFeePerGas"]

# 원래 가스비의 1.5배로 재전송 (최소 10% 인상 필요)
new_max_fee = int(base_fee * 2.0)
new_priority_fee = w3.to_wei(5, "gwei")

# 같은 Nonce로 재전송 (원래 TX 무효화)
replacement_tx = {
    "from": "<HOT_WALLET_ADDRESS>",
    "to": "<RECIPIENT>",
    "value": w3.to_wei(0.01, "ether"),
    "nonce": stuck_nonce,
    "gas": 21000,
    "maxFeePerGas": new_max_fee,
    "maxPriorityFeePerGas": new_priority_fee,
    "chainId": 1,
}
# signed = w3.eth.account.sign_transaction(replacement_tx, private_key)
# w3.eth.send_raw_transaction(signed.rawTransaction)
```

### 3.3 Bitcoin 수수료 추정

```bash
# 다음 블록 포함을 위한 권장 수수료 (sat/vByte)
bitcoin-cli estimatesmartfee 1

# 6블록 이내 포함 예상 수수료
bitcoin-cli estimatesmartfee 6

# 응답 형식: {"feerate": 0.00012345, "blocks": 1}
# feerate (BTC/kB) → sat/vByte = feerate × 100000
```

---

## 4. 트러블슈팅

### 출금 TX가 몇 시간째 Pending 상태

**증상**
- `eth_getTransactionReceipt` 결과가 계속 null

**원인**
- `maxFeePerGas`가 현재 `baseFee`보다 낮아 처리 불가

**진단 명령어**
```python
# 현재 baseFee 확인
base_fee_gwei = w3.from_wei(w3.eth.get_block("latest")["baseFeePerGas"], "gwei")
print(f"현재 baseFee: {base_fee_gwei} Gwei")

# txpool에서 내 TX 확인
pending_txs = w3.geth.txpool.content()
# 내 지갑 주소로 필터링
```

**해결 방법**
- 동일 Nonce로 더 높은 `maxFeePerGas` TX 재전송 (10% 이상 인상)
- 또는 0 ETH 전송으로 Nonce "소모" (TX 취소)

---

### Bitcoin TX 수수료 부족으로 Mempool에서 만료

**증상**
- 오랫동안 Unconfirmed 상태, 결국 Mempool에서 제거됨

**원인**
- 설정한 sat/vByte가 너무 낮아 채굴자가 선택하지 않음
- Bitcoin Core 기본 Mempool 만료 시간: 14일

**해결 방법**
- Child-Pays-for-Parent (CPFP): 수신자가 해당 UTXO를 input으로 하는 새 TX를 높은 수수료로 생성
- Replace-by-Fee (RBF): 원래 TX에 RBF 플래그가 있으면 더 높은 수수료로 교체 가능

---

## 5. 모니터링 및 확인

### 5.1 Pending TX 모니터링

```python
# Ethereum txpool 현황
pending_count = w3.eth.get_block_transaction_count("pending")
print(f"Mempool 대기 TX: {pending_count}개")

# 내 Hot Wallet의 Pending TX 목록
my_txs = w3.geth.txpool.content()
wallet_pending = my_txs.get("pending", {}).get("<HOT_WALLET_ADDRESS>", {})
for nonce, tx in wallet_pending.items():
    print(f"  Nonce {nonce}: {tx}")
```

### 5.2 Prometheus 알림

```yaml
- alert: StuckWithdrawal
  expr: withdrawal_pending_duration_seconds > 1800
  for: 0m
  labels:
    severity: warning
  annotations:
    summary: "출금 TX 30분 이상 Pending 상태"
    action: "가스비 인상하여 TX 재전송 필요"
```

---

## 참고 자료

- [Ethereum TX 구조 (EIP-1559)](https://eips.ethereum.org/EIPS/eip-1559)
- [Bitcoin TX 포맷](https://developer.bitcoin.org/reference/transactions.html)
- 관련 문서: `docs/exchange-ops/withdrawal-management.md`
- 관련 문서: `docs/exchange-ops/gas-fee-management.md`
