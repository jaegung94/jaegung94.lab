[jaegung94.lab](../../../README.md) / [Observability](../README.md)

# Grafana Alloy

[Kubernetes 서비스 디스커버리](docs/02-architecture-config/kubernetes-discovery-guide.md)로 새 Pod를 수집 대상에 추가하고 메트릭, 로그, 트레이스를 각각의 저장소로 보냅니다.

[설치 방법](docs/01-installation/install.md) · [전체 문서](docs/README.md) · [실습 자료](ops/README.md) · [AI 작업 지침](assistant-guide.md)

## 작업별 문서

| 단계 | 문서 |
|------|------|
| 핵심 개념 | [구성 요소](docs/02-architecture-config/architecture-guide.md) · [설정 문법](docs/02-architecture-config/config-language-guide.md) · [Pod 탐색](docs/02-architecture-config/kubernetes-discovery-guide.md) |
| 수집 신호 | [메트릭](docs/03-signals-pipelines/metrics-guide.md) · [로그](docs/03-signals-pipelines/logs-guide.md) · [트레이스](docs/03-signals-pipelines/traces-guide.md) |
| 통합 | [OpenTelemetry](docs/03-signals-pipelines/otel-guide.md) · [통합 실습](docs/05-practice/e2e-practice.md) |
| 운영 | [클러스터링](docs/02-architecture-config/clustering-guide.md) · [모니터링](docs/04-operations/monitoring-guide.md) · [장애 대응](docs/04-operations/troubleshooting-guide.md) |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Chart | `grafana/alloy` |
| Namespace | `monitoring` |
| Metrics backend | Grafana Mimir |
| Logs backend | Grafana Loki |
| Traces backend | Grafana Tempo |
