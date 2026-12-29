[Projects](../../../README.md) / [블록체인 노드 운영](../../README.md)

# 블록체인 노드 모니터링 가이드 (Prometheus + Grafana)

## 1. 개요

블록체인 노드 모니터링은 Prometheus로 메트릭을 수집하고 Grafana로 시각화하는 스택이 표준.
노드 동기화 지연, 피어 이탈, 디스크 포화 등 이슈를 조기에 탐지하여 입금/출금 장애를 예방.
AlertManager를 통해 Slack/PagerDuty로 즉시 알림 발송.

---

## 2. 개념 설명

### 2.1 모니터링 스택 아키텍처

```
[Ethereum Node (Geth)]
        │ :6060/metrics (내장 Prometheus 메트릭)
        ▼
[geth-exporter] 또는 [eth-exporter]
        │
        ▼
[Prometheus]           ← 메트릭 스크레이프 & 저장 (15s 간격)
        │
        ├──▶ [Grafana]      ← 시각화 대시보드
        │
        └──▶ [AlertManager] ← 알림 규칙 평가
                  │
                  ▼
        [Slack / PagerDuty]
```

### 2.2 주요 메트릭 분류

| 카테고리 | 메트릭 예시 | 목적 |
|----------|------------|------|
| 동기화 상태 | `eth_chain_head_block` | 블록 높이 추적 |
| 피어 연결 | `eth_net_peer_count` | 네트워크 연결 상태 |
| 리소스 | `process_resident_memory_bytes` | Geth 메모리 |
| 디스크 | `node_filesystem_avail_bytes` | 데이터 디렉토리 여유 공간 |
| 멤풀 | `eth_txpool_pending` | 대기 트랜잭션 수 |
| Hot Wallet | `hot_wallet_balance` (커스텀) | 잔고 모니터링 |

---

## 3. 실습 / 코드 예제

### 3.1 로컬 모니터링 실습

저장소 최상단에서 아래 명령을 실행합니다. Docker Compose와 Bash가 필요합니다.

```bash
cd labs/projects/crypto-domain/examples/monitoring
read -rs -p 'Grafana 초기 비밀번호 입력 ' GRAFANA_PASSWORD
export GRAFANA_PASSWORD
docker compose config --quiet
docker compose up -d
```

[Compose 설정](../../examples/monitoring/docker-compose.yml)은 Prometheus, Grafana, Alertmanager, Node Exporter를 실행합니다. [Prometheus 대상](http://localhost:9090/targets)에서 `node-exporter`가 응답하는지 확인합니다. [Grafana](http://localhost:3000)에서는 데이터 소스 주소로 `http://prometheus:9090`을 사용합니다. 종료할 때는 같은 터미널에서 `docker compose down`을 실행합니다.

### 3.2 수집 대상

[수집 설정](../../examples/monitoring/prometheus.yml)은 Ethereum exporter를 `host.docker.internal:9101`에서 찾습니다. 이 주소는 호스트에 별도로 준비하는 예제입니다. exporter를 연결하기 전에는 `ethereum-node`가 **DOWN**으로 보입니다. 연결 후에는 실제로 노출되는 메트릭 이름과 레이블을 규칙에 맞춰 확인하세요.

Geth 내장 메트릭을 직접 수집하려면 대상 주소와 `metrics_path`를 해당 노드에 맞게 설정합니다. 아래 지갑 잔고 예제에는 별도의 Pushgateway와 수집 대상 등록이 필요합니다.

### 3.3 알림 확인

[알림 규칙](../../examples/monitoring/alerts.yml)에서 `NodeDown`은 대상에 1분간 연결하지 못한 경우, `NodeSyncBehind`는 블록 높이 차이가 5분간 20을 넘는 경우를 다룹니다. 두 지표가 모두 수집돼야 높이 차이를 계산할 수 있습니다.

기본 [Alertmanager 설정](../../examples/monitoring/alertmanager.yml)은 외부로 메시지를 보내지 않습니다. [Prometheus 알림](http://localhost:9090/alerts)에서 상태를 보고 [Alertmanager](http://localhost:9093)에서 수신을 확인합니다. 다음 Slack 설정은 별도 연동 예제입니다.

### 3.4 AlertManager + Slack 연동

```yaml
# Slack 연동용 alertmanager.yml
global:
  slack_api_url: '<SLACK_WEBHOOK_URL>'
  resolve_timeout: 5m

route:
  group_by: ['alertname', 'severity']
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
  receiver: 'slack-warning'
  routes:
    - match:
        severity: critical
      receiver: 'slack-critical'
      repeat_interval: 1h

receivers:
  - name: 'slack-critical'
    slack_configs:
      - channel: '#infra-critical'
        title: '🔴 [CRITICAL] {{ .GroupLabels.alertname }}'
        text: |
          {{ range .Alerts }}
          *Alert:* {{ .Annotations.summary }}
          *Action:* {{ .Annotations.action }}
          {{ end }}

  - name: 'slack-warning'
    slack_configs:
      - channel: '#infra-warnings'
        title: '⚠️ [WARNING] {{ .GroupLabels.alertname }}'
        text: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'
```

### 3.5 커스텀 Hot Wallet 메트릭 푸시 (Python)

```python
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("<RPC_URL>"))
PUSHGATEWAY_URL = "http://pushgateway:9091"

TOKEN_DECIMALS = {"ETH": 18, "USDT": 6, "USDC": 6}

def push_wallet_metrics():
    registry = CollectorRegistry()
    gauge = Gauge(
        "hot_wallet_balance",
        "Hot Wallet token balance",
        ["token", "chain"],
        registry=registry,
    )

    # ETH 잔고
    eth_balance_raw = w3.eth.get_balance("<HOT_WALLET_ADDRESS>")
    eth_balance = eth_balance_raw / 10 ** 18
    gauge.labels(token="ETH", chain="ethereum").set(eth_balance)

    # USDT 잔고 (ERC-20)
    # usdt_balance = usdt_contract.functions.balanceOf(HOT_WALLET).call() / 10**6
    # gauge.labels(token="USDT", chain="ethereum").set(usdt_balance)

    push_to_gateway(PUSHGATEWAY_URL, job="hot_wallet_monitor", registry=registry)

# 60초마다 실행
import time
while True:
    push_wallet_metrics()
    time.sleep(60)
```

---

## 4. 트러블슈팅

### Grafana에서 Geth 메트릭이 보이지 않음

**증상**
- Grafana 대시보드에 데이터 없음, "No data" 표시

**원인**
- Geth 실행 시 `--metrics` 플래그 미포함 → `/debug/metrics/prometheus` 비활성화

**진단 명령어**
```bash
# Geth 메트릭 엔드포인트 직접 확인
curl http://localhost:6060/debug/metrics/prometheus | head -20
```

**해결 방법**
```bash
# Geth 재실행 시 메트릭 플래그 추가
geth \
  --metrics \
  --metrics.addr 127.0.0.1 \
  --metrics.port 6060 \
  ...
```

---

### Prometheus 스크레이프 실패 (타겟 빨간불)

**증상**
- Prometheus UI의 Targets에서 특정 타겟이 DOWN 상태

**진단 명령어**
```bash
# Prometheus UI에서 확인
curl http://localhost:9090/api/v1/targets | jq '.data.activeTargets[] | {job: .labels.job, health: .health, lastError: .lastError}'
```

**해결 방법**
- 방화벽 규칙으로 Prometheus → 타겟 포트 접근 허용 확인
- 타겟 호스트/포트 설정 재확인

---

### 알림이 Slack에 오지 않음

**증상**
- Prometheus에서 알림 발화됐는데 Slack 메시지 없음

**진단 명령어**
```bash
# AlertManager 현재 알림 상태 확인
curl http://localhost:9093/api/v2/alerts | jq .

# AlertManager 설정 검증
amtool check-config alertmanager.yml
```

**해결 방법**
- `slack_api_url` Webhook URL 유효성 확인
- AlertManager 로그 확인: `docker logs alertmanager`

---

## 5. 모니터링 및 확인

### 5.1 주요 Prometheus 쿼리 (PromQL)

```promql
# 동기화 지연 블록 수
eth_chain_head_block - eth_sync_block_number

# 디스크 사용률 (%)
(1 - node_filesystem_avail_bytes{mountpoint="/data"} / node_filesystem_size_bytes{mountpoint="/data"}) * 100

# Geth 메모리 사용량 (GB)
process_resident_memory_bytes{job="ethereum-node"} / 1024 / 1024 / 1024

# 최근 1시간 블록 생성 속도
rate(eth_chain_head_block[1h])
```

### 5.2 Grafana 공식 대시보드

| 대시보드 | ID | 용도 |
|----------|-----|------|
| Geth Overview | `6976` | Ethereum 노드 전반 |
| Node Exporter Full | `1860` | 서버 리소스 |
| AlertManager | `9578` | 알림 현황 |

Grafana > Import > ID 입력으로 즉시 적용 가능.

---

## 참고 자료

- [Prometheus 공식 문서](https://prometheus.io/docs/)
- [Grafana 공식 문서](https://grafana.com/docs/)
- [Geth 메트릭 가이드](https://geth.ethereum.org/docs/monitoring/metrics)
- [실습 설정 모음](../../examples/monitoring/)
- 관련 문서: `docs/monitoring/alerting-guide.md`
