[jaegung94.lab](../../../README.md) / [Observability](../../README.md)

# Grafana

[Explore](docs/02-datasources-explore/explore-guide.md)에서 특정 시간대의 메트릭과 로그를 조회하고, 반복해서 확인할 쿼리를 대시보드로 구성합니다.

[설치 방법](docs/01-installation/install.md) · [전체 문서](docs/README.md) · [실습 자료](ops/README.md)

## 작업별 문서

| 단계 | 문서 |
|------|------|
| 핵심 개념 | [데이터 소스](docs/02-datasources-explore/datasource-guide.md) · [대시보드 구성](docs/03-dashboards/dashboard-guide.md) |
| 대시보드 | [설계](docs/03-dashboards/dashboard-design-guide.md) · [변수](docs/03-dashboards/variable-guide.md) · [예제](docs/03-dashboards/useful-dashboards.md) |
| 쿼리/탐색 | [PromQL](docs/02-datasources-explore/promql-guide.md) · [LogQL](docs/02-datasources-explore/logql-guide.md) · [Explore](docs/02-datasources-explore/explore-guide.md) |
| 운영 | [알림](docs/04-alerting-slo/alerting-guide.md) · [프로비저닝](docs/05-operations/provisioning-guide.md) · [서비스 수준 목표](docs/04-alerting-slo/slo-guide.md) |
| 장애 대응 | [성능 분석](docs/05-operations/performance-analysis-guide.md) · [당직자 대응 절차](docs/04-alerting-slo/oncall-runbook.md) · [대응 실습](docs/06-practice/practice.md) |

## 도구별 실습 환경

아래 구성은 이 도구의 실습용 예시입니다. [결제 데모](../../08-lab/README.md)는 별도 Compose 구성을 사용합니다.

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Grafana | 11.x |
| Namespace | `monitoring` |
| 주요 데이터소스 | Prometheus/Mimir, Loki, Tempo |

[자체 모니터링](ops/monitoring.md) · [보안 점검](ops/security-checklist.md) · [설정 규칙](ops/grafana-conventions.md)
