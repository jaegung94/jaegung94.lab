# CloudWatch Docs

CloudWatch 기반 로그, 메트릭, 알람, 대시보드, 사용자 관찰성 구성을 정리한 폴더입니다.

## 범위

- CloudWatch Logs, Metrics, Alarm, Dashboard 운영
- Logs Insights, Metric Math, EMF 기반 분석
- EKS/컨테이너 로그 수집과 크로스 계정 관찰성
- RUM, Synthetics, Evidently 같은 사용자 경험 관찰성

## 문서 목록

| 문서 | 설명 |
|------|------|
| [cloudwatch-agent-config.md](cloudwatch-agent-config.md) | CloudWatch Agent 설정과 수집 대상 구성 |
| `cloudwatch-alarm-composite.md` | Composite Alarm 설계와 노이즈 감소 전략 |
| [cloudwatch-container-insights.md](cloudwatch-container-insights.md) | Container Insights 기반 컨테이너 관찰성 |
| `cloudwatch-cross-account.md` | 크로스 계정 관찰성 구성과 운영 기준 |
| [cloudwatch-custom-metric.md](cloudwatch-custom-metric.md) | 커스텀 메트릭 발행과 관리 |
| [cloudwatch-dashboard-best-practice.md](cloudwatch-dashboard-best-practice.md) | 운영 대시보드 설계 Best Practice |
| [cloudwatch-eks-fluentbit.md](cloudwatch-eks-fluentbit.md) | EKS Fluent Bit 로그 수집 구성 |
| [cloudwatch-embedded-metrics.md](cloudwatch-embedded-metrics.md) | Embedded Metric Format 기반 로그/메트릭 통합 |
| [cloudwatch-evidently.md](cloudwatch-evidently.md) | Evidently 기반 Feature Flag와 A/B 테스트 |
| [cloudwatch-log-filter-delete.md](cloudwatch-log-filter-delete.md) | 필터에 매칭되는 로그 스트림 삭제 절차와 주의사항 |
| [cloudwatch-log-insights.md](cloudwatch-log-insights.md) | Logs Insights 쿼리와 로그 분석 |
| [cloudwatch-metric-math.md](cloudwatch-metric-math.md) | Metric Math 표현식과 복합 지표 구성 |
| [cloudwatch-rum.md](cloudwatch-rum.md) | Real User Monitoring 구성과 활용 |
| [cloudwatch-synthetics.md](cloudwatch-synthetics.md) | Synthetics Canary 기반 엔드포인트 점검 |
| [fluent-bit-cloudwatch-opensearch.md](fluent-bit-cloudwatch-opensearch.md) | Fluent Bit으로 CloudWatch Logs와 OpenSearch 동시 전송 |

## 함께 볼 문서

- `../../ops/cli/cloudwatch-queries.sh`
- `../../ops/cli/cloudwatch-delete-filtered-log-streams.sh`
- `../../ops/sdk/cloudwatch_queries.py`
