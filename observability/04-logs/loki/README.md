[jaegung94.lab](../../../README.md) / [Observability](../../README.md)

# Grafana Loki

로그를 구분할 레이블을 정하고 [LogQL](docs/04-logql/logql-basics-guide.md)로 특정 서비스의 오류를 찾습니다.

[전체 문서](docs/README.md) · [실습 자료](ops/README.md)

| 작업 | 관련 문서 |
| --- | --- |
| 설치와 수집 | [Loki 설치](docs/01-installation/install.md) · [레이블 설계](docs/02-concepts/label-guide.md) · [Promtail 수집 파이프라인](docs/03-collection/promtail-guide.md) |
| 조회 | [LogQL 기초](docs/04-logql/logql-basics-guide.md) · [LogQL 심화](docs/04-logql/logql-advanced-guide.md) · [로그 쿼리 실습](docs/07-tutorials/log-query-test.md) |
| 운영 | [Grafana 연동](docs/05-integrations/grafana-integration-guide.md) · [알림](docs/06-operations/alerting-guide.md) · [보존 정책](docs/06-operations/retention-guide.md) |

## 문서 분류

| 분류 | 내용 |
|------|------|
| 설치 | Helm, systemd, Docker Compose, 업그레이드 |
| 핵심 개념 | 레이블 설계, 카디널리티 관리 |
| 쿼리 | LogQL 기초, 파싱, 메트릭 쿼리, 집계 |
| 수집/연동 | Promtail, Grafana Explore, 대시보드 |
| 운영/실습 | 알림, 보존 정책, 로그 쿼리 검증 |

## 도구별 실습 환경

아래 구성은 이 도구의 실습용 예시입니다. [결제 데모](../../08-lab/README.md)는 별도 Compose 구성을 사용합니다.

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Loki | 3.x |
| Collector | Promtail 3.x |
| Namespace | `monitoring` |
| App namespace | `default` |

[자체 모니터링](ops/monitoring.md) · [보안 점검](ops/security-checklist.md) · [설정 규칙](ops/loki-conventions.md)
