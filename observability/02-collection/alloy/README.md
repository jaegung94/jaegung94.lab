[jaegung94.lab](../../../README.md) / [Observability](../../README.md)

# Grafana Alloy

[Kubernetes 서비스 디스커버리](docs/02-architecture-config/kubernetes-discovery-guide.md)로 새 Pod를 수집 대상에 추가하고 메트릭, 로그, 트레이스를 각각의 저장소로 보냅니다.

[설치 방법](docs/01-installation/install.md) · [전체 문서](docs/README.md) · [실습 자료](ops/README.md)

## 작업별 문서

| 단계 | 문서 |
|------|------|
| 핵심 개념 | [구성 요소](docs/02-architecture-config/architecture-guide.md) · [설정 문법](docs/02-architecture-config/config-language-guide.md) · [Pod 탐색](docs/02-architecture-config/kubernetes-discovery-guide.md) |
| 수집 신호 | [메트릭](docs/03-signals-pipelines/metrics-guide.md) · [로그](docs/03-signals-pipelines/logs-guide.md) · [트레이스](docs/03-signals-pipelines/traces-guide.md) |
| 통합 | [OpenTelemetry](docs/03-signals-pipelines/otel-guide.md) · [통합 실습](docs/05-practice/e2e-practice.md) |
| 운영 | [클러스터링](docs/02-architecture-config/clustering-guide.md) · [모니터링](docs/04-operations/monitoring-guide.md) · [장애 대응](docs/04-operations/troubleshooting-guide.md) |

## 도구별 실습 환경

아래 구성은 이 도구의 실습용 예시입니다. [결제 데모](../../08-lab/README.md)는 별도 Compose 구성을 사용합니다.

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Chart | `grafana/alloy` |
| Namespace | `monitoring` |
| Metrics backend | Grafana Mimir |
| Logs backend | Grafana Loki |
| Traces backend | Grafana Tempo |

[자체 모니터링](ops/monitoring.md) · [보안 점검](ops/security-checklist.md) · [설정 규칙](ops/alloy-conventions.md)
