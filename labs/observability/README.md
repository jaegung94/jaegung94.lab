[jaegung94.lab](../../README.md)

# Observability

결제 API의 오류율이 높아졌을 때 알림에서 개별 요청까지 추적하는 실습입니다.

## 장애 분석

[결제 장애 재현](monitoring-test-1/README.md#첫-장애를-재현하기)에서 발생시킨 오류는 아래 순서로 확인합니다. Docker 없이 요청 하나를 추적하려면 [로컬 테스트](../README.md#결제-장애)를 실행합니다.

| 단계 | 확인할 내용 |
| --- | --- |
| 1. 알림 | [오류율과 요청 수](monitoring-test-1/README.md#알림이-울리는-기준)가 경보 조건을 충족했는지 확인 |
| 2. 메트릭 | [Grafana Explore](grafana-practice/docs/02-datasources-explore/explore-guide.md)에서 오류가 늘어난 시간대와 서비스 확인 |
| 3. 로그 | [LogQL](loki-practice/docs/04-logql/logql-basics-guide.md)로 실패한 요청의 `trace_id` 추출 |
| 4. 트레이스 | [같은 ID의 스팬](opentelemetry-practice/docs/03-signals/tracing-guide.md)에서 `payment.authorize`의 시간 초과 확인 |

[알림 규칙 테스트](monitoring-test-1/monitoring/prometheus/rules.test.yml)는 정상 트래픽, 짧은 오류 급증, 지속적인 실패와 복구를 구분합니다.

## 수집과 저장

| 구성 | 실습 |
| --- | --- |
| [Prometheus](prometheus-practice/README.md) | [카운터로 초당 요청 수 계산](prometheus-practice/docs/04-query-rules/promql-guide.md) |
| [Grafana Alloy](alloy-practice/README.md) | [새 Pod를 수집 대상에 등록](alloy-practice/docs/02-architecture-config/kubernetes-discovery-guide.md) |
| [OpenTelemetry](opentelemetry-practice/README.md) | [요청과 하위 작업의 연결 관계 추적](opentelemetry-practice/docs/03-signals/tracing-guide.md) |
| [Loki](loki-practice/README.md) | [로그 필터와 파서 구성](loki-practice/docs/04-logql/logql-basics-guide.md) |
| [Grafana](grafana-practice/README.md) | [서비스 대시보드 구성](grafana-practice/docs/03-dashboards/dashboard-guide.md) |
| [Mimir](mimir-practice/README.md) | [메트릭 장기 저장 설정](mimir-practice/docs/03-ingestion/remote-write-guide.md) |
| [VictoriaMetrics](victoriametrics-practice/README.md) | [vmagent 수집과 전송 설정](victoriametrics-practice/docs/03-ingestion-storage/vmagent-guide.md) |

[결제 모니터링 구성](monitoring-test-1/README.md) · [수집량과 저장 용량 산정](monitoring-test-1/docs/fleet-architecture.md) · [장애 보고서 양식](../../shared/templates/incident-report.md)
