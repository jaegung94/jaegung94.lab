[← Infrastructure](../README.md)

# 엔터프라이즈 아키텍처 구축

AWS Control Tower로 여러 계정이 함께 사용할 기본 환경인 Landing Zone을 구성합니다.

## 계정과 네트워크

| 항목 | 구성 |
| --- | --- |
| [AWS Control Tower](../cloud/architecture-basic/docs/01-guides/01-landing-zone.md) | 계정 생성 절차를 표준화하고 [조직 단위](../cloud/architecture-basic/docs/01-guides/02-ou-strategy.md)별로 보안 규칙을 적용합니다. |
| [Landing Zone](../cloud/aws-basic/docs/platform/landing-zone-architecture.md) | 개발·운영 계정과 로그 보관·감사 계정을 분리하고, 공용 네트워크와 [접근 권한](../cloud/architecture-basic/docs/01-guides/10-iam.md)을 구성합니다. |

[Terraform 계정 구성](../../automation/platform/aws/ops/landing-zone/README.md) · [Control Tower 제어 설정](../../automation/platform/teams/platform/control-tower/main.tf)

## 공통 정책

| 정책 | 기준 | 예시 |
| --- | --- | --- |
| [태깅 정책](../cloud/architecture-basic/docs/01-guides/15-tagging.md) | 태그 이름과 허용값 | `Service=orders` · `Environment=dev` · `Owner=platform` |
| [백업 정책](../cloud/architecture-basic/docs/01-guides/14-backup-dr.md#aws-backup-구성) | 백업 대상, 주기, 보관 기간, 복원 점검 | 운영 DB 매일 백업 · 30일 보관 · 매월 복원 점검 |
| [스케줄 정책](../cloud/aws-basic/ops/lambda/ec2_scheduler/lambda_function.py) | 가동 시간, 시간대, 예외 대상 | 개발용 EC2는 평일 09~19시(한국 시간) 가동 · 상시 가동 서버 제외 |

이 예시에서는 지정한 시간에만 가동할 개발 서버에 `AutoSchedule=true` 태그를 붙입니다. 시작과 중지 시각은 EventBridge Scheduler에 설정합니다.

## FinOps

[비용 할당 태그](../cloud/architecture-basic/docs/01-guides/12-cost-management.md)로 서비스별 지출을 구분합니다. 공용 자원은 사용량에 따라 배분하고, 예산을 초과할 것으로 예상되면 담당 팀에 알립니다.

예를 들어 한 서비스가 공용 로드 밸런서 요청의 30%를 처리했다면 월 100달러 중 30달러를 부담합니다. 직접 비용이 240달러라면 [월 서비스 비용은 270달러](finops.md)입니다.

<details>
<summary>AWS 공식 문서</summary>

[Control Tower와 Landing Zone](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html) · [태그 정책](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html) · [백업 정책](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_backup.html)

</details>
