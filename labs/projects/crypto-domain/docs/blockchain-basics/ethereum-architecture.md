[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# Ethereum 아키텍처 가이드

## 1. 개요

Ethereum은 Account 기반 모델과 EVM(Ethereum Virtual Machine)을 통해 스마트 컨트랙트를 실행하는 프로그래밍 가능한 블록체인.
2022년 The Merge 이후 PoW에서 PoS(Proof of Stake)로 전환, 검증자(Validator)가 블록을 제안하고 확정.
거래소 관점에서는 ERC-20 토큰 입금 감지(이벤트 로그 파싱), EIP-1559 가스비 전략, Finality 기반 Confirmation 정책이 핵심.

---

## 2. 개념 설명

### 2.1 Account 모델

Bitcoin의 UTXO와 달리 각 주소(Address)가 상태(State)를 직접 보유.

```
Ethereum State (상태 트리)
├── EOA (Externally Owned Account)
│   ├── balance: 잔액 (Wei 단위)
│   ├── nonce:   전송한 TX 수 (중복 방지)
│   └── (code, storage: 없음)
│
└── Contract Account (스마트 컨트랙트)
    ├── balance: 보유 ETH
    ├── nonce:   생성한 컨트랙트 수
    ├── code:    EVM 바이트코드
    └── storage: 컨트랙트 상태 (key-value)
```

**거래소 관점**:
- ETH 입금: `tx.to == 내 입금 주소` 이면 감지
- ERC-20 입금: `tx.to == 컨트랙트 주소`, **Transfer 이벤트 로그**에서 실제 수신자 확인 필요

### 2.2 EVM (Ethereum Virtual Machine)

스마트 컨트랙트를 실행하는 격리된 가상 머신. 모든 노드가 동일한 결과를 내보내도록 설계.

```
트랜잭션 실행 흐름:
[EOA 서명된 TX]
       │
       ▼
[EVM 실행]
  ├── Solidity 바이트코드 실행
  ├── Storage 읽기/쓰기
  ├── 이벤트(Event) 발행 → 로그(Log)로 저장
  └── 다른 컨트랙트 호출 가능 (Internal TX)
       │
       ▼
[상태 변경 확정]
[Gas 소비]
```

### 2.3 PoS (Proof of Stake) — The Merge 이후

```
Slot (12초)
  └── 검증자 1명이 블록 제안 (Proposer)
      └── 다른 검증자들이 투표 (Attestation)

Epoch (32 Slots = 약 6.4분)
  └── 2/3 이상 검증자가 동의하면 Checkpoint 확정

Finality:
  └── 2 Epoch (약 12.8분) 후 → Finalized 상태
      → 이론적으로 되돌릴 수 없음 (단, 슬래싱 조건 제외)
```

**거래소 관점**: `Finalized` 블록 도달 후 입금 확정 처리가 가장 안전.
실무에서는 12~20 블록 (약 2~4분) 후 확정 처리로 타협.

### 2.4 블록 구조 (Post-Merge)

```
Block Header
├── parentHash       # 이전 블록 해시
├── stateRoot        # 전체 상태 머클 트리 루트
├── transactionsRoot # 트랜잭션 머클 트리 루트
├── receiptsRoot     # 트랜잭션 영수증 머클 트리 루트
├── logsBloom        # 이벤트 로그 블룸 필터 (빠른 검색용)
├── number           # 블록 높이
├── gasLimit         # 블록 최대 가스
├── gasUsed          # 실제 소비 가스
├── timestamp        # 슬롯 시간
├── baseFeePerGas    # EIP-1559 기본 수수료 (자동 조정)
└── withdrawalsRoot  # 검증자 출금 루트 (Shanghai 이후)
```

### 2.5 EIP-1559 가스비 모델

```
트랜잭션 수수료 = (baseFee + priorityFee) × gasUsed

baseFee:      프로토콜이 자동 결정 → 소각(Burn)
priorityFee:  사용자가 지정 → 검증자에게 지급
maxFeePerGas: 사용자가 허용하는 최대 총 수수료
```

**거래소 출금 전략**:
- `baseFee`의 1.25~2배를 `maxFeePerGas`로 설정 (급등 대비 버퍼)
- `priorityFee`는 1~3 Gwei (빠른 처리 원하면 높게)

### 2.6 Bitcoin vs Ethereum 비교

| 항목 | Bitcoin | Ethereum |
|------|---------|----------|
| 트랜잭션 모델 | UTXO | Account |
| 합의 알고리즘 | PoW (SHA-256) | PoS (Casper) |
| 블록 시간 | ~10분 | ~12초 |
| Finality | 확률적 (6 블록 권장) | 명시적 (~12.8분) |
| 스크립트 | Bitcoin Script (제한적) | EVM (Turing-complete) |
| 주요 클라이언트 | Bitcoin Core | Geth, Erigon, Nethermind |
| 토큰 표준 | 없음 (사토시 단위) | ERC-20, ERC-721 등 |
| 거래소 입금 감지 | UTXO 스캔 | TX `to` + 이벤트 로그 파싱 |

---

## 3. 실습 / 코드 예제

### 3.1 Geth Sepolia 테스트넷 실행

```bash
geth \
  --sepolia \
  --http \
  --http.api eth,net,web3 \
  --http.addr 127.0.0.1 \
  --http.port 8545 \
  --datadir ~/.ethereum/sepolia \
  --syncmode snap \
  --authrpc.jwtsecret /tmp/jwt.hex
```

### 3.2 ETH 입금 감지 (Python)

```python
from web3 import Web3
import time

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# 모니터링할 입금 주소 (checksum 형식)
DEPOSIT_ADDRESSES = {
    Web3.to_checksum_address("0xabc..."): "user_001",
    Web3.to_checksum_address("0xdef..."): "user_002",
}

CONFIRMATION_THRESHOLD = 12  # 12블록 후 확정

def process_block(block_number: int):
    block = w3.eth.get_block(block_number, full_transactions=True)
    current_block = w3.eth.block_number

    for tx in block.transactions:
        to_addr = tx.get("to")
        if to_addr and to_addr in DEPOSIT_ADDRESSES:
            confirmations = current_block - block_number + 1
            amount_eth = w3.from_wei(tx["value"], "ether")
            user_id = DEPOSIT_ADDRESSES[to_addr]

            if confirmations >= CONFIRMATION_THRESHOLD:
                print(f"[ETH 입금 확정] "
                      f"user={user_id} | "
                      f"amount={amount_eth:.6f} ETH | "
                      f"confirmations={confirmations} | "
                      f"tx={tx['hash'].hex()[:16]}...")
            else:
                print(f"[ETH 입금 대기] "
                      f"confirmations={confirmations}/{CONFIRMATION_THRESHOLD}")

last_block = w3.eth.block_number
while True:
    current = w3.eth.block_number
    for bn in range(last_block + 1, current + 1):
        process_block(bn)
    last_block = current
    time.sleep(5)
```

### 3.3 트랜잭션 영수증으로 확인

```bash
# TX 영수증 조회 (status: 1 = 성공, 0 = 실패)
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"eth_getTransactionReceipt","params":["<TX_HASH>"],"id":1}' \
  http://localhost:8545 | jq '{status, blockNumber, gasUsed}'
```

---

## 4. 트러블슈팅

### ERC-20 입금 감지 누락

**증상**
- 사용자가 USDT를 보냈는데 입금 감지가 안 됨
- TX `to` 주소를 확인했더니 토큰 컨트랙트 주소로 되어 있음

**원인**
- ERC-20 전송은 `tx.to = 컨트랙트 주소` → TX만 보면 수신자를 알 수 없음
- Transfer 이벤트 로그를 파싱해야 실제 수신자(`to`) 확인 가능

**해결 방법**
- `eth_getLogs`로 Transfer 이벤트 필터링
- 관련 문서: `docs/tokens-and-defi/erc20-guide.md`

---

### `eth.syncing`이 계속 object 반환 (동기화 안 됨)

**증상**
- `eth.syncing`이 오래도록 false가 되지 않음

**원인**
- Snap sync 중 피어 부족 또는 네트워크 불안정

**진단 명령어**
```bash
geth attach ~/.ethereum/sepolia/geth.ipc
> net.peerCount
> eth.syncing
```

**해결 방법**
```bash
# 부트노드 직접 지정하여 재실행
geth --sepolia --syncmode snap \
  --bootnodes "enode://<BOOTNODE>@<IP>:<PORT>" \
  --datadir ~/.ethereum/sepolia
```

---

### Nonce 오류: "nonce too low"

**증상**
```
Error: nonce too low
```

**원인**
- 오프체인에서 관리하는 Nonce 값이 온체인 상태와 불일치
- 이전 TX가 이미 처리되었는데 같은 Nonce로 재전송 시도

**해결 방법**
```python
# 항상 온체인에서 최신 Nonce 조회
nonce = w3.eth.get_transaction_count(<HOT_WALLET_ADDRESS>, "pending")
```

---

## 5. 모니터링 및 확인

### 5.1 핵심 상태 확인

```bash
# Geth IPC 콘솔 접속
geth attach ~/.ethereum/sepolia/geth.ipc

# 동기화 상태
> eth.syncing
# false = 완료, {currentBlock, highestBlock, ...} = 진행 중

# 최신 블록 번호
> eth.blockNumber

# 피어 수 (20+ 권장)
> net.peerCount

# 가스 가격 (Wei)
> eth.gasPrice
```

### 5.2 Prometheus 메트릭 (geth exporter)

| 메트릭 | 설명 | 정상 기준 |
|--------|------|-----------|
| `eth_chain_head_block` | 최신 블록 번호 | ~12초마다 증가 |
| `eth_net_peer_count` | 피어 수 | >= 10 |
| `eth_sync_block_number` | 동기화 블록 | head와 차이 < 5 |
| `eth_txpool_pending` | 멤풀 대기 TX | 비정상 급증 주의 |
| `process_resident_memory_bytes` | Geth 메모리 | 서버 RAM의 80% 이하 |

---

## 참고 자료

- [Ethereum 공식 문서](https://ethereum.org/developers)
- [EIP-1559 명세](https://eips.ethereum.org/EIPS/eip-1559)
- 관련 문서: `docs/node-operations/ethereum-node-guide.md`
- 관련 문서: `docs/tokens-and-defi/erc20-guide.md`
- 관련 문서: `docs/exchange-ops/deposit-detection.md`
