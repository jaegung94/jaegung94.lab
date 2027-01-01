[← Infrastructure](../README.md)

# 아키텍처 설계

## 설계 방법론

1. **요구사항 정의** — 필요한 기능과 목표 응답 시간, 처리량을 정합니다.
2. **요청 흐름 파악** — 요청 한 건이 어떤 시스템을 거치는지 그립니다.
3. **대안 비교** — 같은 장애 조건에서 각 구성의 처리량과 비용을 비교합니다.
4. **검증** — 최대 부하와 장애를 재현해 목표를 충족하는지 확인합니다.
5. **결정 기록** — 선택한 구성과 이유, 다시 검토할 조건을 남깁니다.

<details>
<summary>잔액 조회 API 설계 예시 · 가용 영역 2개와 3개 비교</summary>

모바일 앱 → 로드 밸런서 → 조회 API → 원장 API

초당 1,200건을 처리하고, 가용 영역 한 곳이 중단돼도 같은 처리량을 유지해야 한다고 가정합니다.

| 구성 | 평소 총 처리 용량 | 한 곳이 중단됐을 때 |
| --- | ---: | ---: |
| 2개 영역에 초당 1,200건씩 | 초당 2,400건 | 초당 1,200건 |
| 3개 영역에 초당 600건씩 | 초당 1,800건 | 초당 1,200건 |

세 영역에 나누면 필요한 총 용량이 줄어듭니다. 실제로는 한 영역을 제외한 상태에서 원장까지 요청을 보내고, 응답 시간과 오류율을 확인한 뒤 비용을 비교합니다.

[설계 과정 전체 보기](https://jaegung94.github.io/posts/cloud-architecture-design-methodology/)

</details>

<details>
<summary>AWS 설계 검토 항목</summary>

| 영역 | 확인할 내용 |
| --- | --- |
| [계정과 권한](../cloud/architecture-basic/docs/01-guides/03-account-strategy.md#계정-분리-기준) | 개발·운영 계정 분리와 팀별 접근 범위 |
| [네트워크](../cloud/aws-basic/docs/network/vpc-subnet-design.md) | VPC 주소, 가용 영역, 서브넷, 내부 API 접근 경로 |
| [보안과 감사](../cloud/architecture-basic/docs/01-guides/11-security-services.md) | 접근 규칙 변경 이력, 감사 로그 보관 위치와 담당자 |
| [재해 복구](../cloud/architecture-basic/docs/01-guides/14-backup-dr.md#복구-목표-정의) | 허용 중단 시간과 데이터 손실 범위, 복원 훈련 결과 |
| [FinOps](finops.md) | 공유 비용을 포함한 요청 1,000건당 비용과 지출 담당자 |

AWS Well-Architected의 [계정 분리](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec01-bp01.html), [네트워크 경계](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec05-bp02.html), [로그 수집](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec04-bp01.html), [재해 복구](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/plan-for-disaster-recovery-dr.html), [비용 최적화](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost-optimization.html)를 이 사례에 맞게 정리했습니다.

</details>

## 구성 요소

[클라우드](../cloud/README.md) · [네트워크와 서버](../networking/README.md) · [데이터와 메시징](../data/README.md)

[조직과 계정](enterprise.md) · [비용 배분](finops.md) · [운영 기준](../operations/README.md)
