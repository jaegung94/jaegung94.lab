[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# Ethereum 노드 (Geth) 운영 가이드

## 1. 개요

Geth(Go Ethereum)는 Ethereum 재단이 유지하는 공식 Execution Client(실행 클라이언트).
거래소는 Geth를 통해 블록 스캔, 잔액 조회, TX 브로드캐스트, ERC-20 이벤트 파싱을 수행.
The Merge 이후 Execution Client(Geth) + Consensus Client(Prysm/Lighthouse 등) 두 개를 함께 실행해야 함.

---

## 2. 개념 설명

### 2.1 Geth 동기화 모드 비교

| 모드 | 설명 | 디스크 용량 (2025) | 거래소 용도 |
|------|------|-------------------|------------|
| `snap` | 최신 상태만 빠르게 동기화 | ~1.2 TB | 일반 입출금 처리 |
| `full` | 전체 블록 검증 (느림) | ~1.2 TB | 보안 중시 |
| `archive` | 모든 과거 상태 저장 | ~14 TB+ | 과거 잔액 조회 필수 |

> 거래소는 Archive 노드를 운영하는 것이 권장됨 — 임의의 과거 블록 시점 잔액 조회 가능

### 2.2 Geth + Consensus Client 구조 (The Merge 이후)

```
[Execution Layer]          [Consensus Layer]
  Geth (Port: 8545)   ←→   Prysm/Lighthouse (Port: 5052)
     │                           │
     │ Engine API (JWT)          │
     │ (Port: 8551)              │
     └───────────────────────────┘
```

- Geth 단독으로는 실행되지 않음 (The Merge 이후)
- Consensus Client가 블록 제안/검증을 담당
- Engine API (JWT 인증)로 두 클라이언트가 통신

### 2.3 중요 포트

| 포트 | 용도 | 외부 노출 |
|------|------|----------|
| 30303 (TCP/UDP) | P2P 피어 연결 | 허용 (필수) |
| 8545 (HTTP) | JSON-RPC | 내부망만 허용 |
| 8546 (WS) | WebSocket RPC | 내부망만 허용 |
| 8551 | Engine API (JWT) | 로컬호스트만 |

---

## 3. 실습 / 코드 예제

### 3.1 Sepolia 테스트넷 설치 및 실행 (macOS)

```bash
# Geth 설치
brew tap ethereum/ethereum
brew install ethereum
geth version

# JWT 시크릿 생성 (Consensus Client와 공유)
openssl rand -hex 32 > /tmp/jwt.hex

# Geth 실행 (Sepolia 테스트넷)
geth \
  --sepolia \
  --http \
  --http.api eth,net,web3,debug \
  --http.addr 127.0.0.1 \
  --http.port 8545 \
  --ws \
  --ws.api eth,net,web3 \
  --ws.port 8546 \
  --datadir ~/.ethereum/sepolia \
  --syncmode snap \
  --authrpc.jwtsecret /tmp/jwt.hex \
  --authrpc.port 8551
```

### 3.2 Prysm (Consensus Client) 설치 및 연결

```bash
# Prysm 설치
curl https://raw.githubusercontent.com/prysmaticlabs/prysm/master/prysm.sh --output prysm.sh
chmod +x prysm.sh

# Beacon Node 실행 (Sepolia)
./prysm.sh beacon-chain \
  --sepolia \
  --execution-endpoint=http://localhost:8551 \
  --jwt-secret=/tmp/jwt.hex \
  --datadir=~/.prysm/sepolia \
  --accept-terms-of-use
```

### 3.3 Geth 상태 확인 (IPC 콘솔)

```bash
# IPC 콘솔 접속
geth attach ~/.ethereum/sepolia/geth.ipc

# 동기화 상태
> eth.syncing
# false = 완료, {currentBlock, highestBlock, ...} = 진행 중

# 현재 블록
> eth.blockNumber

# 피어 수
> net.peerCount

# 가스 가격 (Wei → Gwei 변환)
> web3.fromWei(eth.gasPrice, "gwei")
```

### 3.4 geth.toml 설정 파일로 실행 (권장)

```toml
# ~/.ethereum/geth.toml
[Eth]
SyncMode = "snap"
NetworkId = 11155111  # Sepolia

[Node]
DataDir = "/data/ethereum"
HTTPHost = "127.0.0.1"
HTTPPort = 8545
HTTPModules = ["eth", "net", "web3", "debug"]
WSHost = "127.0.0.1"
WSPort = 8546

[Node.P2P]
ListenAddr = ":30303"
MaxPeers = 50

[Metrics]
Enabled = true
HTTP = "127.0.0.1"
Port = 6060
```

```bash
geth --config ~/.ethereum/geth.toml --authrpc.jwtsecret /tmp/jwt.hex
```

### 3.5 systemd 서비스 등록 (Linux 프로덕션)

```ini
# /etc/systemd/system/geth.service
[Unit]
Description=Geth Ethereum Node
After=network.target

[Service]
User=ethereum
ExecStart=/usr/bin/geth \
  --config /etc/geth/geth.toml \
  --authrpc.jwtsecret /etc/geth/jwt.hex
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
systemctl enable geth
systemctl start geth
journalctl -u geth -f
```

---

## 4. 트러블슈팅

### 동기화가 특정 블록에서 멈춤

**증상**
- `eth.syncing.currentBlock`이 오래 변화 없음
- 로그에 `snap server disconnected` 반복

**원인**
- Snap 동기화 과정에서 상태 데이터 제공 피어 부족

**진단 명령어**
```bash
geth attach /data/ethereum/geth.ipc
> net.peerCount
> admin.peers  # 연결된 피어 목록 확인
```

**해결 방법**
```bash
# 부트노드 추가 (Sepolia)
geth ... \
  --bootnodes "enode://4e5e...@138.197.51.181:30303,enode://143e...@146.190.1.103:30303"
```

---

### Engine API 연결 오류: "engine API not available"

**증상**
```
WARN [..] Engine API disabled     reason=missing jwt-secret
```

**원인**
- `--authrpc.jwtsecret` 미설정 또는 Consensus Client의 JWT와 불일치

**해결 방법**
```bash
# 동일한 JWT 파일을 Geth와 Consensus Client에 모두 지정
openssl rand -hex 32 > /etc/geth/jwt.hex
# Geth: --authrpc.jwtsecret /etc/geth/jwt.hex
# Prysm: --jwt-secret /etc/geth/jwt.hex
```

---

### 디스크 용량 부족으로 노드 중단

**증상**
- Geth 프로세스 종료, 로그에 `database compaction failed`

**원인**
- LevelDB 데이터 디렉토리 디스크 포화

**해결 방법**
```bash
# 디스크 사용량 확인
df -h /data
du -sh /data/ethereum/geth/chaindata

# 스냅샷 정리 (Archive 아닌 경우)
geth snapshot prune-state --datadir /data/ethereum
```

---

### RPC 응답 오류: "execution reverted"

**증상**
- `eth_call` 또는 컨트랙트 함수 호출 시 revert

**원인**
- 컨트랙트 조건 불충족 또는 잘못된 파라미터

**해결 방법**
```bash
# debug_traceTransaction으로 상세 원인 확인
curl -X POST ... \
  --data '{"method":"debug_traceTransaction","params":["<TX_HASH>",{}],"id":1}' \
  http://localhost:8545 | jq '.result.returnValue'
```

---

## 5. 모니터링 및 확인

### 5.1 핵심 메트릭 확인

```bash
# JSON-RPC로 주요 상태 확인
# 블록 번호
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' \
  http://localhost:8545 | jq -r '.result' | xargs printf '%d\n'

# 동기화 상태
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"eth_syncing","params":[],"id":1}' \
  http://localhost:8545 | jq .result

# 피어 수
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"net_peerCount","params":[],"id":1}' \
  http://localhost:8545 | jq -r '.result' | xargs printf '%d\n'
```

### 5.2 Prometheus 메트릭 (Geth 내장)

Geth는 `--metrics` 플래그로 Prometheus 메트릭을 6060 포트로 노출.

| 메트릭 | 설명 | 정상 기준 |
|--------|------|-----------|
| `eth_chain_head_block` | 최신 블록 | ~12초마다 증가 |
| `eth_net_peer_count` | 피어 수 | >= 10 |
| `p2p_peers` | P2P 연결 피어 수 | >= 10 |
| `txpool_pending` | 멤풀 대기 TX | 급증 시 주의 |
| `system_disk_readcount` | 디스크 읽기 | 급증 시 I/O 병목 |

### 5.3 핵심 알림 규칙

```yaml
groups:
  - name: ethereum_node
    rules:
      - alert: GethNodeDown
        expr: up{job="geth"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Geth 노드 응답 없음"

      - alert: GethSyncLag
        expr: eth_chain_head_block - eth_sync_block_number > 20
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Geth 동기화 지연: {{ $value }} 블록"

      - alert: GethLowPeers
        expr: eth_net_peer_count < 5
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "피어 수 부족: {{ $value }}개"
```

---

## 참고 자료

- [Geth 공식 문서](https://geth.ethereum.org/docs)
- [Geth CLI Reference](https://geth.ethereum.org/docs/fundamentals/command-line-options)
- 관련 문서: `docs/blockchain-basics/ethereum-architecture.md`
- 관련 문서: `docs/monitoring/prometheus-setup.md`
- 설정 예제: `configs/geth-config.toml`
