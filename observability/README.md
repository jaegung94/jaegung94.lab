[← jaegung94.lab](../README.md)

# <img src="../.github/images/observability.svg" width="44" alt="">Observability

**[결제 API의 503 오류 재현하기](../fundamentals/local.md#결제-장애)**<br>
Python으로 정상 요청과 실패 요청을 한 건씩 보내 봅니다.

**[오류가 났는데 알림이 오지 않는 이유](monitoring-test-1/README.md#알림이-울리는-기준)**<br>
오류율이 같아도 요청 수와 지속 시간에 따라 달라지는 경보를 비교합니다.

**[로그 한 줄에서 실패한 호출 찾기](monitoring-test-1/README.md#첫-장애를-재현하기)**<br>
Grafana에서 `trace_id`로 결제 승인 시간 초과를 추적합니다.

<details>
<summary>모니터링 도구와 운영 자료</summary>

- **메트릭** · [Prometheus](prometheus-practice/README.md) · [PromQL로 요청 수 계산](prometheus-practice/docs/04-query-rules/promql-guide.md) · [알림 규칙 테스트](monitoring-test-1/monitoring/prometheus/rules.test.yml)
- **수집** · [Grafana Alloy](alloy-practice/README.md) · [Pod 자동 발견](alloy-practice/docs/02-architecture-config/kubernetes-discovery-guide.md) · [OpenTelemetry](opentelemetry-practice/README.md) · [트레이스와 스팬](opentelemetry-practice/docs/03-signals/tracing-guide.md)
- **로그와 시각화** · [Loki](loki-practice/README.md) · [LogQL](loki-practice/docs/04-logql/logql-basics-guide.md) · [Grafana](grafana-practice/README.md) · [Explore](grafana-practice/docs/02-datasources-explore/explore-guide.md) · [대시보드](grafana-practice/docs/03-dashboards/dashboard-guide.md)
- **장기 저장** · [Mimir](mimir-practice/README.md) · [Remote Write](mimir-practice/docs/03-ingestion/remote-write-guide.md) · [VictoriaMetrics](victoriametrics-practice/README.md) · [vmagent](victoriametrics-practice/docs/03-ingestion-storage/vmagent-guide.md)
- **운영** · [결제 모니터링](monitoring-test-1/README.md) · [저장 용량 산정](monitoring-test-1/docs/fleet-architecture.md) · [장애 보고서 양식](../automation/shared/templates/incident-report.md)

</details>
