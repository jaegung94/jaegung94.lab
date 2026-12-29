# /node-check — 노드 상태 진단 가이드

## 사용법

```
/node-check <체인>
```

**예시:**
```
/node-check ethereum
/node-check bitcoin
```

## 실행 내용

지정한 체인의 노드 상태를 진단하는 명령어 목록과 해석 방법을 출력합니다.

---

### ethereum

**1. 동기화 상태 확인**
```bash
# IPC 콘솔 연결
geth attach <DATADIR>/geth.ipc

# 동기화 상태 (false = 완료, object = 진행 중)
> eth.syncing

# 현재 블록 번호
> eth.blockNumber

# 피어 수 (10개 이상 권장)
> net.peerCount
```

**2. JSON-RPC로 확인**
```bash
# 블록 번호
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' \
  http://localhost:8545 | jq -r '.result' | xargs printf '%d\n'

# 동기화 상태
curl -s -X POST -H "Content-Type: application/json" \
  --data '{"jsonrpc":"2.0","method":"eth_syncing","params":[],"id":1}' \
  http://localhost:8545 | jq .
```

**3. 프로세스 및 리소스 확인**
```bash
# Geth 프로세스 상태
systemctl status geth

# 메모리/CPU 사용량
ps aux | grep geth

# 디스크 사용량
df -h <DATADIR>
du -sh <DATADIR>
```

**4. 로그 확인**
```bash
journalctl -u geth -f --no-pager | grep -E "(ERROR|WARN|block|peer)"
```

**5. 정상 판단 기준**
| 항목 | 정상 | 주의 | 비정상 |
|------|------|------|--------|
| `eth.syncing` | `false` | 진행 중 (허용) | 장시간 정지 |
| 피어 수 | 20+ | 5~10 | 5 미만 |
| 블록 증가 | ~12초마다 | - | 수분간 정지 |
| 디스크 | >20% 여유 | 15~20% | <15% |

---

### bitcoin

**1. 기본 상태**
```bash
bitcoin-cli getblockchaininfo
bitcoin-cli getnetworkinfo
bitcoin-cli getmempoolinfo
```

**2. 동기화 확인**
```bash
# 현재 블록 높이 vs 헤더 높이
bitcoin-cli getblockchaininfo | jq '{blocks, headers, verificationprogress}'

# 피어 목록
bitcoin-cli getpeerinfo | jq 'length'
```

**3. 정상 판단 기준**
| 항목 | 정상 | 주의 |
|------|------|------|
| `verificationprogress` | > 0.9999 | < 0.999 |
| `blocks == headers` | 동기화 완료 | 차이 있으면 진행 중 |
| 피어 수 | 8+ | 3 미만 |
