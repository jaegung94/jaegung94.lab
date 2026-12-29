[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# Bitcoin 아키텍처 가이드

## 1. 개요

Bitcoin은 UTXO(Unspent Transaction Output) 모델을 기반으로 동작하는 P2P 전자 화폐 시스템.
PoW(Proof of Work) 합의 알고리즘을 통해 약 10분마다 블록을 생성하며, 이중 지불(Double Spend)을 방지.
거래소 관점에서는 UTXO 스캔 방식의 입금 감지, 충분한 Confirmation 후 확정 처리, Reorg 대응이 핵심.

---

## 2. 개념 설명

### 2.1 UTXO (Unspent Transaction Output) 모델

잔액을 "계좌 잔고" 형태로 저장하지 않고, 소비되지 않은 출력(UTXO)의 집합으로 관리.

```
TX_A (Coinbase - 채굴 보상)
  output[0]: Alice → 50 BTC

TX_B (Alice → Bob 전송)
  input[0]:  TX_A.output[0] (50 BTC 소비)
  output[0]: Bob   → 30 BTC
  output[1]: Alice → 19.9999 BTC (잔돈)
  fee:       0.0001 BTC (채굴자 수수료)

TX_C (Bob → Carol 전송)
  input[0]:  TX_B.output[0] (30 BTC 소비)
  output[0]: Carol → 29.999 BTC
  output[1]: Bob   → 0 BTC (잔돈 없음)
```

**거래소 입금 감지**: 내 주소로 들어오는 새 UTXO를 스캔하면 됨.

```bash
# 새 블록 이후 내 주소로 온 UTXO 스캔
bitcoin-cli listsinceblock <LAST_KNOWN_BLOCK_HASH>
```

### 2.2 블록 구조

```
Block #<N>
├── Block Header (80 bytes)
│   ├── version          # 블록 버전
│   ├── previousblockhash # 이전 블록 해시 (체인 연결)
│   ├── merkleroot       # 트랜잭션 머클 트리 루트
│   ├── time             # Unix 타임스탬프
│   ├── bits             # 난이도 목표값
│   └── nonce            # PoW 솔루션
└── Block Body
    ├── txcount          # 트랜잭션 수
    └── transactions[]   # 트랜잭션 목록 (첫 번째는 Coinbase TX)
```

### 2.3 PoW (Proof of Work) 채굴

채굴자는 `SHA-256(SHA-256(header)) < target` 조건을 만족하는 `nonce`를 찾아야 함.
난이도는 2,016블록(약 2주)마다 자동 조정 — 항상 10분 블록 시간 목표.

```
목표 해시: 0000000000000000000XXXXX...
채굴자가 찾아야 하는: Hash < 목표값
→ 앞 자리 0이 많을수록 난이도 높음
```

### 2.4 P2P 네트워크

- **Full Node**: 모든 블록/트랜잭션 검증, UTXO 집합 유지
- **SPV Node**: 블록 헤더만 다운로드, Merkle Proof로 검증
- **Bitcoin Core 기본 포트**: P2P `8333` (mainnet), RPC `8332`

### 2.5 거래소 운영 관점

| 항목 | 상세 | 거래소 대응 |
|------|------|-------------|
| Confirmation 수 | 3~6 블록 권장 | 금액 크기에 따라 차등 적용 |
| 블록 시간 | 약 10분 | 입금 대기 UI에 예상 시간 표시 |
| Reorg 위험 | 일반적으로 1~2블록 깊이까지 | 6 Confirmation 후 확정 처리 |
| `txindex=1` | 과거 TX 조회에 필수 | 거래소는 반드시 활성화 |
| Archive vs Pruned | Pruned는 과거 UTXO 조회 불가 | 거래소는 Full 또는 Pruned 최소화 |

---

## 3. 실습 / 코드 예제

### 3.1 Bitcoin Core 테스트넷 실행

```bash
# bitcoin.conf 설정
cat > ~/.bitcoin/bitcoin.conf << 'EOF'
testnet=1
server=1
rpcuser=myuser
rpcpassword=mypassword
rpcallowip=127.0.0.1
rpcport=18332
txindex=1
EOF

# 데몬 실행
bitcoind -daemon

# 블록체인 정보 확인
bitcoin-cli -testnet getblockchaininfo
```

### 3.2 입금 모니터링 (Python)

```python
import subprocess
import json
import time

RPC_USER = "<RPC_USER>"
RPC_PASS = "<RPC_PASS>"
RPC_PORT = 18332  # testnet

def rpc(method: str, params: list = []) -> dict:
    cmd = [
        "bitcoin-cli",
        f"-rpcuser={RPC_USER}",
        f"-rpcpassword={RPC_PASS}",
        f"-rpcport={RPC_PORT}",
        method,
        *[str(p) for p in params],
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return json.loads(result.stdout)

last_block_hash = rpc("getbestblockhash")

while True:
    # 마지막 확인 블록 이후의 TX 목록
    result = rpc("listsinceblock", [last_block_hash])
    for tx in result.get("transactions", []):
        if tx["category"] == "receive":
            confirmations = tx["confirmations"]
            if confirmations >= 3:  # 3 Confirmation 이상만 처리
                print(f"[입금 확정] address={tx['address']}, "
                      f"amount={tx['amount']} BTC, "
                      f"confirmations={confirmations}, "
                      f"txid={tx['txid'][:16]}...")
    last_block_hash = result["lastblock"]
    time.sleep(60)  # 1분마다 체크
```

### 3.3 특정 트랜잭션 조회

```bash
# 트랜잭션 상세 조회 (txindex=1 필요)
bitcoin-cli -testnet getrawtransaction <TX_HASH> true

# 주소별 수신 목록
bitcoin-cli -testnet listreceivedbyaddress 3 true  # 최소 3 Confirmation
```

---

## 4. 트러블슈팅

### 노드 동기화가 멈춤

**증상**
- `getblockchaininfo`의 `blocks`와 `headers` 값이 오래 일치하지 않음
- `verificationprogress`가 오랫동안 증가하지 않음

**원인**
- 피어 연결 부족 또는 네트워크 문제

**진단 명령어**
```bash
bitcoin-cli getpeerinfo | jq 'length'  # 피어 수 확인
bitcoin-cli getnetworkinfo | jq '.connections'
```

**해결 방법**
```bash
# bitcoin.conf에 하드코딩된 시드 노드 추가
echo "addnode=seed.bitcoin.sipa.be" >> ~/.bitcoin/bitcoin.conf
bitcoin-cli stop && bitcoind -daemon
```

---

### `getrawtransaction` 오류: "No such mempool or blockchain transaction"

**증상**
```
error: No such mempool or blockchain transaction. Use gettransaction for wallet transactions.
```

**원인**
- `txindex=1` 설정 없이 Bitcoin Core 실행 → 내 지갑 외 TX 조회 불가

**해결 방법**
```bash
# bitcoin.conf에 txindex 추가
echo "txindex=1" >> ~/.bitcoin/bitcoin.conf

# 재시작 후 인덱스 재빌드 (시간 소요)
bitcoin-cli stop
bitcoind -daemon -reindex
```

---

### 입금 금액이 예상과 다름 (수수료 차감)

**증상**
- 사용자가 1 BTC를 보냈는데 입금 감지 금액이 적음

**원인**
- BTC는 송신자가 수수료를 output에서 차감하는 구조
- `amount` 필드 = 실제 수신 금액 (수수료 제외)

**해결 방법**
- `listsinceblock`의 `amount` 필드를 그대로 사용 (이미 수수료 제외값)
- 사용자에게는 수신 금액 기준으로 입금 처리

---

## 5. 모니터링 및 확인

### 5.1 핵심 상태 확인 명령어

```bash
# 동기화 진행률 (1.0 = 완료)
bitcoin-cli getblockchaininfo | jq '{blocks, headers, verificationprogress}'

# 피어 연결 수
bitcoin-cli getnetworkinfo | jq '.connections'

# 멤풀 상태
bitcoin-cli getmempoolinfo | jq '{size, bytes}'

# 최신 블록 시간 (Unix timestamp → KST 변환)
bitcoin-cli getblock $(bitcoin-cli getbestblockhash) | jq '.time' | xargs -I{} date -d @{}
```

### 5.2 Prometheus 메트릭 (bitcoin-exporter)

| 메트릭 | 설명 | 정상 기준 |
|--------|------|-----------|
| `bitcoin_blocks` | 현재 블록 높이 | 지속 증가 |
| `bitcoin_peers` | 연결된 피어 수 | >= 8 |
| `bitcoin_mempool_size` | 멤풀 TX 수 | 비정상 급증 시 주의 |
| `bitcoin_verification_progress` | 동기화 진행률 | > 0.9999 |

---

## 참고 자료

- [Bitcoin Developer Documentation](https://developer.bitcoin.org/reference/)
- [Bitcoin Core RPC Reference](https://developer.bitcoin.org/reference/rpc/)
- 관련 문서: `docs/node-operations/bitcoin-node-guide.md`
- 관련 문서: `docs/exchange-ops/deposit-detection.md`
