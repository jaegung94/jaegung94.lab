[jaegung94.lab](../../../README.md) / [Observability](../../README.md)

# Prometheus

수집한 카운터를 [PromQL](docs/04-query-rules/promql-guide.md)로 조회해 초당 요청 수를 계산하고 알림 규칙을 설정합니다.

[설치 방법](docs/01-installation/install.md) · [전체 문서](docs/README.md) · [실습 자료](ops/README.md)

## 작업별 문서

| 단계 | 문서 |
|------|------|
| 핵심 개념 | [구성 요소](docs/02-architecture/architecture-guide.md) · [메트릭 유형](docs/03-scrape-exporters/metrics-types-guide.md) |
| 쿼리 | [PromQL](docs/04-query-rules/promql-guide.md) · [쿼리 결과 저장](docs/04-query-rules/recording-rules-guide.md) |
| Kubernetes 연동 | [ServiceMonitor](docs/03-scrape-exporters/service-monitor-guide.md) · [Exporter](docs/03-scrape-exporters/exporters-guide.md) |
| 알림/저장소 | [알림](docs/04-query-rules/alerting-guide.md) · [저장소](docs/05-storage-remote-write/storage-guide.md) · [Remote Write](docs/05-storage-remote-write/remote-write-guide.md) |
| 운영 | [고가용성](docs/06-operations/ha-guide.md) · [대규모 운영](docs/06-operations/large-scale-operations-guide.md) · [장애 대응](docs/06-operations/troubleshooting-guide.md) |
| 통합 | [Grafana 연동](docs/06-operations/grafana-integration-guide.md) · [통합 실습](docs/07-practice/e2e-practice.md) |

## 도구별 실습 환경

아래 구성은 이 도구의 실습용 예시입니다. [결제 데모](../../08-lab/README.md)는 별도 Compose 구성을 사용합니다.

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| 배포 | kube-prometheus-stack Helm Chart |
| Namespace | `monitoring` |
| Storage | EBS PVC |
| Remote storage | Grafana Mimir |

[자체 모니터링](ops/monitoring.md) · [보안 점검](ops/security-checklist.md) · [설정 규칙](ops/prometheus-conventions.md)
