[jaegung94.lab](../../../README.md) / [Observability](../../README.md)

# Grafana Mimir

[Remote Write](docs/03-ingestion/remote-write-guide.md)로 메트릭을 전송하고 Grafana Mimir가 장기 보관한 데이터를 조회합니다.

[전체 문서](docs/README.md) · [실습 자료](ops/README.md)

| 작업 | 관련 문서 |
| --- | --- |
| 구성과 저장 | [Mimir 설치](docs/01-installation/install.md) · [아키텍처](docs/02-architecture/architecture-guide.md) · [스토리지](docs/04-storage/storage-guide.md) · [멀티 테넌시](docs/07-tenancy/multi-tenancy-guide.md) |
| 수집과 조회 | [Remote Write](docs/03-ingestion/remote-write-guide.md) · [Grafana 데이터소스](docs/05-query/grafana-datasource-guide.md) · [통합 실습](docs/10-tutorials/e2e-practice.md) |
| 규칙과 알림 | [Recording Rules](docs/06-rules-alerting/recording-rules-guide.md) · [Alerting](docs/06-rules-alerting/alerting-guide.md) |
| 운영 | [Compactor](docs/09-operations/compactor-guide.md) · [HA](docs/09-operations/ha-guide.md) · [Monitoring](docs/09-operations/monitoring-guide.md) · [GitOps](docs/08-delivery/gitops-guide.md) · [장애 대응](docs/09-operations/troubleshooting-guide.md) |

## 도구별 실습 환경

아래 구성은 이 도구의 실습용 예시입니다. [결제 데모](../../08-lab/README.md)는 별도 Compose 구성을 사용합니다.

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Chart | `grafana/mimir-distributed` |
| Namespace | `monitoring` |
| Storage | S3 + IRSA |
| Region | `ap-northeast-2` |

[자체 모니터링](ops/monitoring.md) · [보안 점검](ops/security-checklist.md) · [설정 규칙](ops/mimir-conventions.md)
