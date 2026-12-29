[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# Bitcoin 노드 (Bitcoin Core) 운영 가이드

## 1. 개요

Bitcoin Core는 Bitcoin 네트워크의 레퍼런스 구현체로, 거래소 Bitcoin 입출금 처리의 기반.
거래소는 `txindex=1`을 활성화하여 임의의 과거 TX를 조회하고, `listsinceblock`으로 입금을 감지.
Pruned 모드는 과거 UTXO 조회가 불가하므로 거래소는 Full 노드 또는 Pruned 최소화를 권장.

---

## 2. 개념 설명

### 2.1 주요 동기화 모드

| 모드 | 설명 | 디스크 (2025) | 거래소 적합도 |
|------|------|--------------|--------------|
| Full | 전체 블록 검증 | ~650 GB | 권장 |
| Pruned | 오래된 블록 삭제 | ~10 GB | 비권장 (과거 TX 조회 불가) |

### 2.2 중요 포트

| 포트 | 용도 | 외부 노출 |
|------|------|----------|
| 8333 (TCP) | P2P (mainnet) | 허용 (필수) |
| 18333 (TCP) | P2P (testnet) | 허용 |
| 8332 (TCP) | RPC (mainnet) | 내부망만 |
| 18332 (TCP) | RPC (testnet) | 내부망만 |

### 2.3 거래소에서 핵심 RPC 명령어

| 명령어 | 용도 |
|--------|------|
| `listsinceblock` | 마지막 처리 블록 이후 수신 TX 목록 |
| `getrawtransaction` | TX 상세 조회 (txindex=1 필요) |
| `gettransaction` | 내 지갑 TX 조회 |
| `sendrawtransaction` | 출금 TX 브로드캐스트 |
| `estimatesmartfee` | 수수료 추정 |
| `getblockchaininfo` | 동기화 상태 |

---

## 3. 실습 / 코드 예제

### 3.1 macOS 설치 및 실행

```bash
# 설치
brew install bitcoin

# 설정 파일 생성
mkdir -p ~/.bitcoin
cat > ~/.bitcoin/bitcoin.conf << 'EOF'
testnet=1
server=1
daemon=1
rpcuser=myuser
rpcpassword=mypassword
rpcallowip=127.0.0.1
rpcport=18332
txindex=1
dbcache=2048
EOF

# 실행
bitcoind

# 상태 확인
bitcoin-cli -testnet getblockchaininfo | jq '{blocks, headers, verificationprogress}'
```

### 3.2 systemd 서비스 등록 (Linux)

```ini
# /etc/systemd/system/bitcoind.service
[Unit]
Description=Bitcoin daemon
After=network.target

[Service]
User=bitcoin
ExecStart=/usr/bin/bitcoind -datadir=/data/bitcoin -conf=/etc/bitcoin/bitcoin.conf
Restart=on-failure
RestartSec=30

[Install]
WantedBy=multi-user.target
```

### 3.3 입금 모니터링 (Python)

```python
import subprocess
import json
import time

def btc_rpc(method: str, *params) -> dict:
    result = subprocess.run(
        ["bitcoin-cli",
         "-rpcuser=<RPC_USER>",
         "-rpcpassword=<RPC_PASS>",
         "-rpcport=18332",
         method, *[str(p) for p in params]],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"RPC 오류: {result.stderr}")
    return json.loads(result.stdout)

DEPOSIT_ADDRESSES = {
    "tb1qxxx...": "user_001",
    "tb1qyyy...": "user_002",
}
CONFIRMATIONS_REQUIRED = 3

# 마지막 처리한 블록 해시 (DB에서 조회)
last_block_hash = btc_rpc("getbestblockhash")

while True:
    data = btc_rpc("listsinceblock", last_block_hash)

    for tx in data.get("transactions", []):
        if tx["category"] != "receive":
            continue
        if tx["address"] not in DEPOSIT_ADDRESSES:
            continue
        if tx["confirmations"] < CONFIRMATIONS_REQUIRED:
            continue

        user = DEPOSIT_ADDRESSES[tx["address"]]
        print(f"[BTC 입금 확정] user={user} | "
              f"amount={tx['amount']} BTC | "
              f"confirmations={tx['confirmations']} | "
              f"txid={tx['txid'][:16]}...")

    last_block_hash = data["lastblock"]
    time.sleep(60)
```

### 3.4 주요 RPC 명령어 실습

```bash
# 블록체인 동기화 상태
bitcoin-cli -testnet getblockchaininfo

# 최신 블록 해시
bitcoin-cli -testnet getbestblockhash

# 트랜잭션 조회 (txindex=1 필요)
bitcoin-cli -testnet getrawtransaction <TX_HASH> true

# 지갑 수신 내역 (최소 3 Confirmation)
bitcoin-cli -testnet listreceivedbyaddress 3 true

# 마지막 블록 이후 내역
bitcoin-cli -testnet listsinceblock <BLOCK_HASH>

# 수수료 추정 (다음 블록)
bitcoin-cli -testnet estimatesmartfee 1

# 피어 연결 수
bitcoin-cli -testnet getnetworkinfo | jq '.connections'

# 멤풀 현황
bitcoin-cli -testnet getmempoolinfo
```

---

## 4. 트러블슈팅

### `getrawtransaction` 실패: "No such mempool or blockchain transaction"

**증상**
```
error: No such mempool or blockchain transaction.
Use gettransaction for wallet transactions.
```

**원인**
- `txindex=1` 미설정 → 내 지갑 외 TX 조회 불가

**해결 방법**
```bash
echo "txindex=1" >> ~/.bitcoin/bitcoin.conf
bitcoin-cli stop
bitcoind -reindex  # 기존 블록 재인덱싱 (시간 소요)
```

---

### 동기화 완료 후 새 블록이 안 들어옴

**증상**
- `getblockchaininfo`의 `blocks`가 오랫동안 변화 없음

**진단 명령어**
```bash
bitcoin-cli getnetworkinfo | jq '{connections, localaddresses}'
bitcoin-cli getpeerinfo | jq 'length'
```

**해결 방법**
```bash
# 시드 노드 수동 추가
bitcoin-cli addnode "seed.bitcoin.sipa.be" "add"
bitcoin-cli addnode "dnsseed.bluematt.me" "add"
```

---

### Wallet not loaded 오류

**증상**
- `listreceivedbyaddress` 실행 시 "Wallet not loaded" 오류

**원인**
- `-disablewallet` 옵션으로 실행했거나 지갑 파일 없음

**해결 방법**
```bash
# 지갑 생성
bitcoin-cli createwallet "exchange_wallet"

# 기존 지갑 로드
bitcoin-cli loadwallet "exchange_wallet"

# Watch-only 주소 임포트 (잔고 조회만 필요한 경우)
bitcoin-cli importaddress <ADDRESS> "" false
```

---

## 5. 모니터링 및 확인

### 5.1 핵심 상태 확인

```bash
# 한 번에 모든 상태 확인
bitcoin-cli getblockchaininfo | jq '{
  chain,
  blocks,
  headers,
  verificationprogress,
  pruned
}'

# 피어 상태
bitcoin-cli getpeerinfo | jq '[.[] | {addr, subver, synced_blocks}]'

# 멤풀 현황
bitcoin-cli getmempoolinfo | jq '{size, bytes, maxmempool}'
```

### 5.2 Prometheus 알림

```yaml
groups:
  - name: bitcoin_node
    rules:
      - alert: BitcoinNodeDown
        expr: up{job="bitcoin"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Bitcoin 노드 응답 없음"

      - alert: BitcoinSyncLagging
        expr: bitcoin_headers - bitcoin_blocks > 100
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Bitcoin 동기화 지연: {{ $value }}블록 뒤처짐"

      - alert: BitcoinLowPeers
        expr: bitcoin_peers < 3
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Bitcoin 피어 수 부족: {{ $value }}개"
```

---

## 참고 자료

- [Bitcoin Core RPC Reference](https://developer.bitcoin.org/reference/rpc/)
- [bitcoin.conf 옵션 전체 목록](https://github.com/bitcoin/bitcoin/blob/master/share/examples/bitcoin.conf)
- 설정 파일: `configs/bitcoin.conf`
- 관련 문서: `docs/blockchain-basics/bitcoin-architecture.md`
- 관련 문서: `docs/exchange-ops/deposit-detection.md`
