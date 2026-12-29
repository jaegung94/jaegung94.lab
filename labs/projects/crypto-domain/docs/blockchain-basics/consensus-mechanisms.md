[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 합의 알고리즘 (Consensus Mechanisms) 가이드

## 1. 개요

합의 알고리즘(Consensus Algorithm)은 분산 네트워크의 모든 노드가 블록체인 상태에 동의하는 방법.
알고리즘의 종류에 따라 블록 확정 시간(Finality), Reorg 가능성, 에너지 소비가 크게 달라짐.
거래소 관점에서는 각 체인의 Finality 특성에 맞춰 Confirmation 수와 입금 확정 정책을 설계해야 함.

---

## 2. 개념 설명

### 2.1 PoW (Proof of Work)

```
[채굴자들]
    │ SHA-256 해시 반복 계산
    │ SHA-256(SHA-256(header + nonce)) < target
    ▼
[가장 먼저 찾은 채굴자] → 블록 제안
    │
    ▼
[다른 노드들] → 검증 후 체인에 추가
    │
    ▼
[6 Confirmation] → 사실상 되돌리기 불가 (확률적 Finality)
```

- **사용 체인**: Bitcoin
- **Finality**: 확률적 (Probabilistic) — 블록이 쌓일수록 되돌리기 어려워짐
- **장점**: 검증된 보안, 단순한 구조
- **단점**: 에너지 소비, 느린 블록 시간 (10분)

### 2.2 PoS (Proof of Stake)

```
[검증자 풀] (32 ETH 이상 스테이킹)
    │
    ├── Slot마다 1명이 블록 제안 (무작위 선택)
    │
    └── 나머지 검증자들이 투표 (Attestation)
            │ 2/3 이상 동의
            ▼
        [Checkpoint 확정]
            │ 2 Epoch (약 12.8분)
            ▼
        [Finalized] → 되돌리기 불가능 (명시적 Finality)
```

- **사용 체인**: Ethereum (The Merge, 2022년 9월)
- **Finality**: 명시적 (Explicit) — 2 Epoch 후 완전 확정
- **장점**: 에너지 효율, 빠른 블록 시간 (12초), 명확한 Finality
- **단점**: 부유한 검증자 중심, 슬래싱(Slashing) 리스크

### 2.3 DPoS (Delegated Proof of Stake)

```
[토큰 홀더들]
    │ 대표 검증자(BP/Witness) 선출 투표
    ▼
[21~100명의 대표 검증자]
    │ 라운드 로빈으로 블록 생성
    ▼
[빠른 블록 확정] (3초 이하)
```

- **사용 체인**: Tron (27명 SR), EOS (21명 BP)
- **Finality**: 매우 빠름 (수초 내)
- **장점**: 높은 처리량(TPS), 낮은 수수료
- **단점**: 중앙화 위험, 담합 가능성

### 2.4 BFT 계열 (Byzantine Fault Tolerant)

- **PBFT**: 3f+1개 노드 중 f개 이하 악의적 노드 허용
- **Tendermint (Cosmos)**: PBFT 변형, 즉각적 Finality
- **HotStuff (Libra/Diem)**: 파이프라인 BFT

### 2.5 합의 알고리즘 비교

| 항목 | PoW (BTC) | PoS (ETH) | DPoS (TRX) |
|------|-----------|-----------|------------|
| 블록 시간 | ~10분 | ~12초 | ~3초 |
| Finality 유형 | 확률적 | 명시적 | 확률적 (빠름) |
| Finality 시간 | ~60분 (6블록) | ~12.8분 | ~15초 |
| 검증자 수 | 수천명 채굴자 | 수십만명 검증자 | 27명 SR |
| 에너지 소비 | 매우 높음 | 낮음 | 낮음 |
| 중앙화 위험 | 채굴 풀 집중 | 대규모 스테이커 | SR 담합 |

### 2.6 거래소 Confirmation 정책

| 체인 | 권장 Confirmation | 이유 |
|------|------------------|------|
| Bitcoin | 3~6 블록 | 확률적 Finality, 블록 시간 10분 |
| Ethereum | 12~20 블록 | Finalized 전 실용적 타협 |
| Tron | 20 블록 | 빠르지만 SR 집중화 위험 |
| Arbitrum | 1 블록 + L1 확정 | L2는 L1 Finality 의존 |

---

## 3. 실습 / 코드 예제

### 3.1 Ethereum Finalized 블록 확인

```python
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# Finalized 블록 (가장 안전한 확정 기준)
finalized = w3.eth.get_block("finalized")
print(f"Finalized block: {finalized['number']}")

# Safe 블록 (Finalized보다 빠른 확정)
safe = w3.eth.get_block("safe")
print(f"Safe block: {safe['number']}")

# Latest 블록
latest = w3.eth.get_block("latest")
print(f"Latest block: {latest['number']}")
print(f"Latest - Finalized: {latest['number'] - finalized['number']} blocks")
```

### 3.2 Chain Reorg 감지

```python
from web3 import Web3
import time

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# 최근 N개 블록의 해시를 저장하여 Reorg 감지
block_history = {}
WATCH_DEPTH = 20  # 최근 20블록 모니터링

def check_reorg():
    current_block = w3.eth.block_number
    for i in range(current_block - WATCH_DEPTH, current_block + 1):
        block = w3.eth.get_block(i)
        block_hash = block["hash"].hex()

        if i in block_history and block_history[i] != block_hash:
            print(f"⚠️  REORG 감지! 블록 {i}의 해시가 변경됨")
            print(f"   이전: {block_history[i][:16]}...")
            print(f"   현재: {block_hash[:16]}...")

        block_history[i] = block_hash

while True:
    check_reorg()
    time.sleep(15)
```

---

## 4. 트러블슈팅

### Finalized 블록이 업데이트되지 않음

**증상**
- `eth_getBlockByNumber("finalized")` 결과가 오래 바뀌지 않음

**원인**
- Beacon Chain 검증자들의 Attestation 부족 (네트워크 이슈)
- 노드가 Consensus Layer(Beacon Node)와 연결 끊김

**진단 명령어**
```bash
# Consensus Layer 연결 확인
curl http://localhost:5052/eth/v1/node/syncing | jq .
```

**해결 방법**
```bash
# Geth + Consensus Client (예: Prysm) 재시작
systemctl restart geth
systemctl restart prysm-beacon
```

---

### Chain Reorg 후 입금 이중 처리

**증상**
- 입금 처리 후 Reorg로 해당 블록이 교체됨 → 입금 취소 필요

**원인**
- 충분한 Confirmation 전에 입금 확정 처리

**해결 방법**
- 처리 전 Confirmation 수 재확인
- `finalized` 태그 블록에 포함된 TX만 확정 처리
- Reorg 감지 알림 → 수동 검토 프로세스

---

## 5. 모니터링 및 확인

### 5.1 Ethereum Finality 모니터링

```bash
# Finalized vs Latest 차이 (블록 수)
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"eth_getBlockByNumber","params":["finalized",false],"id":1}' \
  http://localhost:8545 | jq '.result.number' | xargs printf '%d\n'
```

### 5.2 Prometheus 알림: Finality 지연

```yaml
- alert: EthereumFinalityLag
  expr: eth_chain_head_block - eth_chain_finalized_block > 64
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "Ethereum Finality 지연: {{ $value }} 블록 차이"
```

---

## 참고 자료

- [Ethereum PoS 공식 문서](https://ethereum.org/developers/docs/consensus-mechanisms/pos)
- [Bitcoin PoW 설명](https://developer.bitcoin.org/devguide/mining.html)
- 관련 문서: `docs/blockchain-basics/ethereum-architecture.md`
- 관련 문서: `docs/exchange-ops/deposit-detection.md`
