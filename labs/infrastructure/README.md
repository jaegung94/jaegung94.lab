[← jaegung94.lab](../../README.md)

# <img src="../../.github/images/infrastructure.svg" width="44" alt="">Infrastructure

## AWS 아키텍처 설계

| 설계 영역 | 먼저 결정할 내용 |
| --- | --- |
| [계정과 권한](../cloud/architecture-basic/docs/01-guides/03-account-strategy.md#계정-분리-기준) | 개발·운영 계정의 경계와 팀별 접근 권한 |
| [네트워크](../projects/cloud-portfolio/README.md) | VPC 주소, 가용 영역, 서브넷, 계층 간 허용 경로 |
| [보안과 감사](../cloud/architecture-basic/docs/01-guides/11-security-services.md) | 위협 탐지 범위, 감사 로그 보관 위치와 대응 담당자 |
| [가용성과 재해 복구](../cloud/architecture-basic/docs/01-guides/14-backup-dr.md#복구-목표-정의) | 허용 중단 시간과 데이터 손실 범위에 맞는 복구 방식 |
| [FinOps](finops.md) | 서비스별 비용 귀속, 공유 비용 배분, 예산과 이상 지출 알림 |

<details>
<summary>설계 검토 예시 · 내부 API</summary>

- **계정** · 개발용 역할로 운영 계정의 리소스를 변경할 수 없는가?
- **네트워크** · 사내 요청이 내부 로드 밸런서를 거치며, 서버에 직접 접근하는 경로는 차단되는가?
- **보안** · 누가 언제 접근 규칙을 바꿨는지 별도 감사 계정에서 확인할 수 있는가?
- **복구** · 한 가용 영역을 잃어도 남은 서버가 피크 부하를 처리하는가? 복원 훈련에서 목표 시간과 데이터 복구 시점을 달성했는가?
- **비용** · 공유 자원까지 포함한 요청 1,000건당 비용과 비용 증가를 조사할 담당자가 정해져 있는가?

AWS Well-Architected의 [계정 분리](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec01-bp01.html), [네트워크 경계](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec05-bp02.html), [로그 수집](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec04-bp01.html), [재해 복구](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/plan-for-disaster-recovery-dr.html), [비용 최적화](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost-optimization.html)를 이 사례에 맞게 정리했습니다.

</details>
