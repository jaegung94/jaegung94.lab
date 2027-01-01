[jaegung94.lab](../../../README.md) / [Observability](../../README.md)

# VictoriaMetrics

[vmagent](docs/03-ingestion-storage/vmagent-guide.md)의 수집 대상과 전송 경로를 설정하고 VictoriaMetrics 클러스터에 저장된 메트릭을 조회합니다.

[설치 방법](docs/01-installation/install.md) · [전체 문서](docs/README.md) · [실습 자료](ops/README.md)

## 작업별 문서

| 단계 | 문서 |
|------|------|
| 핵심 개념 | [구성 요소](docs/02-architecture/architecture-guide.md) · [저장소](docs/03-ingestion-storage/storage-guide.md) |
| 데이터 흐름 | [vmagent](docs/03-ingestion-storage/vmagent-guide.md) · [Grafana 데이터 소스](docs/04-query-alerting/grafana-datasource-guide.md) |
| 규칙/알림 | [쿼리 결과 저장](docs/03-ingestion-storage/recording-rules-guide.md) · [알림](docs/04-query-alerting/alerting-guide.md) |
| 운영 | [고가용성](docs/05-operations/ha-guide.md) · [모니터링](docs/05-operations/monitoring-guide.md) · [장애 대응](docs/05-operations/troubleshooting-guide.md) |

## 도구별 실습 환경

아래 구성은 이 도구의 실습용 예시입니다. [결제 데모](../../08-lab/README.md)는 별도 Compose 구성을 사용합니다.

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Chart | `vm/victoria-metrics-k8s-stack` |
| Namespace | `monitoring` |
| Storage | EBS gp3 |
| Region | `ap-northeast-2` |

[자체 모니터링](ops/monitoring.md) · [보안 점검](ops/security-checklist.md) · [설정 규칙](ops/victoriametrics-conventions.md)
