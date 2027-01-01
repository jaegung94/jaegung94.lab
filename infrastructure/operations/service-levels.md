[← Infrastructure](../README.md)

# 서비스 수준 관리

잔액 조회 API의 월간 요청 성공률을 기준으로 한 예시입니다.

| 용어 | 의미 | 예시 |
| --- | --- | --- |
| SLA · 서비스 수준 협약 | 고객과 합의한 기준과 미달 시 조치 | 성공률 99.9% 미만이면 서비스 크레딧 제공 |
| SLO · 서비스 수준 목표 | 운영팀이 지키려는 목표 | 성공률 99.95% 이상 |
| SLI · 서비스 수준 지표 | 실제로 측정한 값 | 100만 건 중 700건 실패 → 성공률 99.93% |

## 오류 예산

목표가 99.95%라면 100만 건 중 500건까지 실패를 허용합니다. 700건이 실패한 달에는 **SLA는 충족했지만 SLO는 달성하지 못했습니다.** 오류 예산을 200건 초과했습니다.

[SRE 방법론](https://jaegung94.github.io/posts/sre-methodology/) · [가용성 계산](../../fundamentals/10-system-design/concepts/reliability.md#가용성-계산) · [Grafana 대시보드와 알림](../../observability/06-alerting/grafana/docs/04-alerting-slo/slo-guide.md) · [Google SRE의 서비스 수준 목표](https://sre.google/sre-book/service-level-objectives/)
