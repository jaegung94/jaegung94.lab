[← Infrastructure](../README.md)

# FinOps 설계

**내부 API의 월 비용이 늘었다면 요청이 늘었을까, 한 건을 처리하는 비용이 올랐을까?**

| 결정 | 내부 API 예시 |
| --- | --- |
| 비용 귀속 | 계정으로 환경을 구분하고 `Service`, `Environment`, `Owner`를 [비용 할당 태그](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)로 활성화합니다. |
| 공유 비용 | 공용 로드 밸런서는 서비스별 요청 수 비율로 나눕니다. 요청 크기 차이가 크면 전송량 등 다른 배분 기준을 검토합니다. |
| 미분류 비용 | 태그가 없거나 배분 근거가 없는 비용은 별도 항목으로 남기고 매주 플랫폼 팀이 소유자를 찾습니다. |
| 예산 | 월 예산의 실제 사용액이 80%에 이르면 서비스 팀에, 월말 예상액이 100%를 넘으면 비용 담당자에게도 알립니다. |
| 이상 지출 | [Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/getting-started-ad.html) 알림을 받으면 계정·리전·사용 유형을 최근 배포 내역과 대조합니다. |

## 한 달 비용을 배분해 보기

한 달간 직접 비용은 240달러이고 공용 로드 밸런서 비용은 100달러입니다. 전체 요청 1,000만 건 중 이 API가 300만 건을 처리했다고 가정합니다.

| 계산 | 결과 |
| --- | ---: |
| 공유 비용 배분액 · 100달러 × 30% | 30달러 |
| 월 서비스 비용 · 240달러 + 30달러 | **270달러** |
| 요청 1,000건당 비용 · 270달러 ÷ 3,000 | **0.09달러** |

다음 달에 요청이 400만 건, 서비스 비용이 360달러라면 단가는 같습니다. 같은 요청 수에 비용이 480달러라면 단가가 0.12달러로 올랐으므로 서버 가동 시간과 전송량부터 비교합니다.

금액과 알림 기준은 설계 예시입니다. [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html)는 비용 집계에 시차가 있으므로 예산 알림만으로 지출 상한을 보장할 수 없습니다.
