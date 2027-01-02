[주문 큐 실습](README.md) · [기업 사례](CASES.md) · [모듈의 책임과 인터페이스](../../../02-devops-sre-platform/03-infrastructure-as-code/MODULES.md)

# AWS 계정, Terraform 루트와 모듈을 어디서 나눌까

**먼저 운영 주문 큐 하나를 변경할 때 함께 바뀌어도 되는 범위를 정한다.** 가상의 주문 서비스에서는 주문 팀이 서울 리전의 큐와 실패 큐를 관리한다. 네트워크 팀은 여러 서비스가 공유하는 VPC를 맡는다. 주문 팀의 배포 권한과 상태 파일에서는 VPC를 제외한다.

## 1. 계정, 루트, 모듈, 저장소를 따로 결정한다

| 경계 | 결정할 질문 | 주문 서비스 예시 |
|---|---|---|
| AWS 계정 | 누가 어떤 리소스에 접근할 수 있고 어떤 한도를 공유해도 되는가? | 개발과 운영을 다른 계정에 둔다. |
| 루트와 상태 | 무엇을 함께 계획·잠금·적용·복구할 것인가? | 운영 네트워크와 운영 큐의 상태 키와 역할을 분리한다. |
| 재사용 모듈 | 어떤 구성을 여러 곳에서 같은 규칙으로 만들 것인가? | 표준 큐와 실패 큐, 재시도 정책을 묶는다. |
| Git 저장소 | 누가 코드를 읽고 검토하며 언제 버전을 출시할 것인가? | 서비스 루트는 한 저장소에서 시작하고 독립 배포가 필요해진 공통 모듈은 버전으로 배포한다. |

한 저장소에서 수십 개의 상태를 관리할 수 있다. 반대로 한 루트가 여러 자식 모듈을 호출해도 **하나의 상태와 잠금**을 공유한다. `network.tf`를 `vpc.tf`와 `routes.tf`로 나눠도 실행 범위는 그대로다. [AWS의 코드 구성 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html) · [HashiCorp의 모듈 조합 원칙](https://developer.hashicorp.com/terraform/language/modules/develop/composition)

### 계정 예시

```text
AWS Organizations
├── 관리 계정                        조직·결제·위임 설정
├── Security OU
│   ├── log-archive                 감사 로그 보관
│   └── security-tooling            보안 탐지·점검
├── Infrastructure OU
│   ├── network                     공유 연결과 DNS
│   └── automation                  CI 및 상태 보관 예시
└── Workloads OU
    ├── NonProd OU → orders-dev
    └── Prod OU    → orders-prod
```

OU(조직 단위)는 비슷한 정책이 필요한 계정을 묶는다. SCP는 멤버 계정의 권한 상한을 정하며 실제 작업 권한은 IAM 등에서 부여한다. 관리 계정의 사용자·역할에는 SCP가 적용되지 않으므로 관리 계정 접근을 별도로 제한한다. [AWS Organizations의 OU 설계](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_ous_best_practices.html) · [SCP의 적용 범위](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [관리 계정 보호](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_best-practices_mgmt-acct.html)

**계정 생성과 서비스 배포의 인수인계** · 서비스 팀이 소유 팀, 환경, 데이터 등급, 비용 귀속, 허용 리전을 제출한다. 플랫폼 팀이 계정·OU·감사 로그·접근 역할을 준비한다. 계정 식별자와 사용 가능한 역할을 넘긴 뒤에 서비스 루트가 큐 등을 만든다. AFT를 선택했다면 계정 요청, 프로비저닝 시 추가 처리, 전체 계정 공통 설정, 계정별 설정을 구분한다. 애플리케이션 리소스는 서비스 배포 단계에서 관리한다. [AFT 공식 범위](https://docs.aws.amazon.com/controltower/latest/userguide/aft-overview.html) · [AWS가 공개한 계정 요청 저장소](https://github.com/aws-samples/aft-sample-account-request)

## 2. 디렉터리는 배포 경계를 보여 주도록 만든다

다음은 설명을 위한 저장소 설계다. `live` 아래 마지막 디렉터리 각각이 독립 루트다. `modules`는 여기에 포함된 로컬 구현 또는 별도 배포용 소스의 위치를 그린 것이다.

```text
infra/
├── bootstrap/state/                          상태 저장소와 접근 역할
├── landing-zone/
│   ├── organization/                         조직·정책
│   └── logging/                              감사 기반
├── modules/
│   ├── network-baseline/                     네트워크 표준
│   └── orders-queue/                         큐와 실패 큐의 표준
├── live/
│   ├── dev/ap-northeast-2/
│   │   ├── network/
│   │   ├── orders-queue/
│   │   └── orders-worker/
│   └── prod/ap-northeast-2/
│       ├── network/
│       ├── orders-queue/
│       │   ├── backend.tf                    상태 위치와 잠금
│       │   ├── versions.tf                   CLI와 공급자 제약
│       │   ├── providers.tf                  대상 계정·리전
│       │   ├── main.tf                       호출할 모듈과 운영 입력
│       │   ├── outputs.tf                    외부에 제공할 값
│       │   └── .terraform.lock.hcl           선택된 공급자와 체크섬
│       └── orders-worker/
├── policies/                                 계획 검사와 정책 테스트
└── catalog/                                  루트·소유 팀·의존 관계
```

**분리 기준** · 큐가 워커 교체 중에도 남아야 하고 담당자나 배포 주기가 다르다면 위처럼 나눈다. 같은 팀이 항상 함께 배포하고 독립 복구가 필요 없다면 한 루트에서 두 모듈을 조합하는 편이 단순하다. 루트를 지나치게 쪼개면 출력 전달, 실행 순서, 역할과 장애 대응 절차가 함께 늘어난다. [Indeed가 설명한 분리 기준](https://www.hashicorp.com/en/resources/how-indeed-used-terraform-in-its-move-to-aws)

### 서로 다른 루트 사이의 값 전달

```text
network       ── 서브넷 ID ──┐
                             ├──→ orders-worker
orders-queue  ── 큐 ARN ─────┘
```

1. 같은 루트 안에서는 `module.orders_queue.arn`을 다른 모듈의 입력으로 넘긴다.
2. 다른 루트라면 필요한 값만 내보낸다. 예를 들어 큐를 만드는 루트가 AWS Systems Manager Parameter Store의 `/orders/prod/v1/queue-arn`에 값을 기록하고 워커는 그 경로만 읽는다. 경로별 쓰기·읽기 권한과 소유자를 지정한다.
3. 값의 의미가 바뀌면 `v2`를 먼저 추가한다. 생산자를 적용하고 소비자의 새 계획을 확인한다. 모든 소비자가 전환한 뒤 `v1`을 제거한다. 기존 ARN을 교체할 때는 양쪽 큐의 메시지 처리와 재시도 경로도 확인한다.

`terraform_remote_state`가 노출하는 것은 루트 출력이지만, S3에서 상태를 읽는 주체는 원본 전체를 받을 수 있다. 민감한 값이 섞인 경우 별도의 공유 경로를 사용한다. HCP Terraform·TFE에서는 `tfe_outputs`도 검토할 수 있다. [HashiCorp의 상태 공유 방식과 접근 범위](https://developer.hashicorp.com/terraform/language/state/remote-state-data)

## 3. 모듈을 하나의 유지보수 단위로 관리한다

```text
orders-queue/
├── README.md            목적, 입력 단위, 기본값, 호환성, 담당 팀
├── versions.tf          필요한 공급자의 출처와 호환 버전
├── variables.tf         공개 입력, 타입, 검증 조건
├── main.tf              큐, 실패 큐, 재시도 연결
├── outputs.tf           소비자가 사용할 ARN과 URL
├── examples/basic/      최소 사용 예시
├── tests/               정상 값과 경계값, 이전 버전에서의 전환
└── CHANGELOG.md         사용자 영향, 이전 절차, 지원 종료 일정
```

`README.md`와 예제에는 사용자가 결정해야 할 값을 적는다. 큐 이름과 보관 일수는 입력으로 받되 암호화처럼 조직에서 항상 요구하는 값은 모듈에서 정한다. 공급자 설정과 백엔드는 실행 루트가 맡는다. 자식 모듈은 `required_providers`에 의존성을 선언하고 루트에서 구성한 공급자를 사용한다. 리전이 여럿이면 루트를 나누거나 공급자 별칭을 명시적으로 전달한다. [모듈의 공급자 설정](https://developer.hashicorp.com/terraform/language/modules/develop/providers) · [표준 모듈 구조](https://developer.hashicorp.com/terraform/language/modules/develop/structure) · [AWS의 재사용 모듈 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html)

| 선택 | 적합한 조건 | 변경이 전파되는 방식과 주의점 |
|---|---|---|
| 한 저장소의 상대 경로 | 소유 팀이 같고 경로와 모듈을 함께 바꾼다. | 같은 커밋을 쓰는 모든 호출자가 새 구현을 읽는다. 운영에서 다른 PR을 적용해도 이미 병합된 공통 변경이 함께 들어갈 수 있다. |
| Git 저장소에서 특정 커밋 참조 | 환경마다 같은 코드를 다른 시점에 채택한다. | `source`의 `?ref=`에 고정 커밋을 넣고 갱신 PR을 만든다. 여러 모듈을 한 저장소에 둔 경우 해당 하위 경로까지 지정한다. |
| 사내 모듈 레지스트리 | 여러 팀이 독립적으로 버전을 올리고 사용처를 찾는다. | `version`으로 정확한 출시 버전을 고정하고 변경 기록, 지원 기간과 담당자를 관리한다. |

**예시** · 아래는 회사의 가상 레지스트리를 사용하는 운영 루트다. [실습 입력](inputs/variables.tf)과 같은 형식이며 레지스트리 주소와 계정은 가상이다.

```hcl
module "orders_queue" {
  source  = "registry.example.com/platform/orders-queue/aws"
  version = "1.4.2"

  name = "orders-prod"
  retention_days = {
    source = 4
    dlq    = 14
  }
}
```

[모듈 소스와 버전 지정](https://developer.hashicorp.com/terraform/language/modules/configuration) · [직접 읽어 볼 공개 SQS 모듈](https://github.com/terraform-aws-modules/terraform-aws-sqs) · [해당 모듈의 사용 예제](https://github.com/terraform-aws-modules/terraform-aws-sqs/blob/master/examples/complete/main.tf)

### 버전은 세 종류를 구분한다

| 대상 | 기록 위치 | 변경할 때 |
|---|---|---|
| Terraform CLI | `required_version` 호환 범위와 CI 실행 이미지의 정확한 버전 | 검증 환경에서 먼저 실행하고 계획과 적용이 같은 버전을 쓰게 한다. |
| AWS 등 공급자 | `required_providers`와 루트별 `.terraform.lock.hcl` | 일반 CI에서는 잠금 파일을 그대로 읽고, 업그레이드 PR에서만 후보를 갱신해 버전·체크섬·계획을 검토한다. |
| 재사용 모듈 | 레지스트리 버전, Git 커밋, 로컬 경로가 속한 커밋 | 소비 환경별 채택 버전을 기록한다. 로컬 상대 경로에는 독립적인 `version`을 지정할 수 없다. |

`.terraform.lock.hcl`에는 공급자 선택이 기록된다. **원격 모듈 버전은 별도로 고정해야 한다.** 운영에 `main` 브랜치를 그대로 연결하면 코드 검토 시점과 초기화 시점의 구현이 달라질 수 있다. [HashiCorp의 의존성 잠금 파일 설명](https://developer.hashicorp.com/terraform/language/files/dependency-lock)

**릴리스 예시** · 모듈 담당자는 기존 큐의 ARN과 이름을 유지한 채 선택형 경보를 추가해 `1.5.0`을 발행한다. 서비스 팀은 `1.4.2 → 1.5.0`을 개발에서 먼저 시험한다. 경보의 기본값이 꺼져 있다면 기존 호출 예제에서 예상치 않은 리소스 변경이 없어야 한다. 운영 전환 PR은 검증한 버전과 결과를 인용하고 운영 계획을 새로 만든다. 입력 삭제나 기본 동작 변경은 호환성 검토, 이전 예제, 구버전 지원 종료일을 갖춘 별도 출시로 다룬다.

<details>
<summary>주문 큐 모듈의 내부 구현 보기</summary>

이 모듈 예시는 AWS 공급자 6.x를 가정한다. 기존 [서브넷 실습](../README.md)의 AWS 공급자 5.100.0과 독립된 예시다. [로컬 시험](inputs/tests/retention.tftest.hcl)은 입력만 검증하며 아래 리소스를 만들지 않는다.

일 단위 정수와 `원본 < DLQ ≤ 14일`은 예시 팀이 정한 입력 규칙이다. [SQS API](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_SetQueueAttributes.html)에서는 60초부터 14일까지 초 단위로 지정할 수 있다. 예제는 큐 접근 IAM, 알림, 태그, 소비자의 처리 시간 설정을 생략한다.

변수 선언은 [variables.tf](inputs/variables.tf)에서 확인한다.

### versions.tf와 main.tf

공급자 요구 사항은 모듈이 선언하고, 실제 AWS 계정과 리전을 지정하는 `provider`는 호출하는 루트에 둔다. 아래 `maxReceiveCount`는 예시 값이다. 실제 재시도 횟수는 소비자와 장애 복구 목표에 맞춘다.

```hcl
terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = ">= 6.0, < 7.0" }
  }
}

resource "aws_sqs_queue" "source" {
  name                      = var.name
  message_retention_seconds = var.retention_days.source * 86400
  sqs_managed_sse_enabled   = true
}

resource "aws_sqs_queue" "dlq" {
  name                      = "${var.name}-dlq"
  message_retention_seconds = var.retention_days.dlq * 86400
  sqs_managed_sse_enabled   = true
}

resource "aws_sqs_queue_redrive_allow_policy" "dlq" {
  queue_url = aws_sqs_queue.dlq.url
  redrive_allow_policy = jsonencode({
    redrivePermission = "byQueue"
    sourceQueueArns   = [aws_sqs_queue.source.arn]
  })
}

resource "aws_sqs_queue_redrive_policy" "source" {
  queue_url = aws_sqs_queue.source.url
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dlq.arn
    maxReceiveCount     = 5
  })

  depends_on = [aws_sqs_queue_redrive_allow_policy.dlq]
}
```

### outputs.tf

```hcl
output "arn" {
  value = aws_sqs_queue.source.arn
}

output "url" {
  value = aws_sqs_queue.source.url
}
```

큐를 먼저 만들고 두 큐를 참조하는 정책을 별도 리소스에 둔다. 실패 큐는 이 원본 큐에서 들어오는 메시지만 받도록 지정했다. [AWS 공급자의 SQS 큐 정의](https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/sqs_queue.html.markdown) · [원본 큐의 재시도 정책](https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/sqs_queue_redrive_policy.html.markdown) · [실패 큐의 허용 정책](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/sqs_queue_redrive_allow_policy.html.markdown)

</details>

## 4. 상태 저장과 AWS 실행 권한을 분리한다

여기서는 CLI와 S3 백엔드를 선택했다. HCP Terraform에서 상태와 실행을 관리하는 구성은 워크스페이스별 권한과 실행 기록을 사용한다. Terraform CLI의 `workspace`는 같은 구성에서 상태를 선택하는 기능이다. 개발·운영에 별도 자격 증명과 접근 통제가 필요하면 각각 별도의 실행 구성을 둔다. [CLI 워크스페이스의 한계](https://developer.hashicorp.com/terraform/language/state/workspaces) · [HCP Terraform 워크스페이스](https://developer.hashicorp.com/terraform/cloud-docs/workspaces)

### S3 백엔드와 운영 공급자 예시

아래 이름과 계정 번호는 설명용이다. 상태 버킷과 KMS 키는 별도 부트스트랩 절차로 먼저 준비한다. 예시는 팀이 사용할 최소 CLI 버전을 1.11로 정했고, 기본 CLI 워크스페이스에서 루트마다 한 키를 사용한다.

```hcl
terraform {
  required_version = ">= 1.11, < 2.0"

  backend "s3" {
    bucket       = "example-org-prod-tfstate"
    key          = "orders-prod/ap-northeast-2/orders-queue/terraform.tfstate"
    region       = "ap-northeast-2"
    encrypt      = true
    kms_key_id   = "arn:aws:kms:ap-northeast-2:000000000000:key/00000000-0000-0000-0000-000000000000"
    use_lockfile = true
  }
}

provider "aws" {
  region              = "ap-northeast-2"
  allowed_account_ids = ["111111111111"]
}
```

이 조각은 저장 위치와 대상 계정 확인을 보여 준다. 두 계정의 역할 인수, 신뢰 정책과 공급자 제약은 생략했다. 백엔드 인증과 AWS 공급자 인증은 독립적으로 설정한다. 위 `allowed_account_ids`는 워크로드 공급자에만 적용된다. 중앙 상태 계정에 대한 접근은 그 계정의 역할·버킷·키 정책으로 별도 제한한다. [AWS 백엔드 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/backend.html) · [AWS 보안 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/security.html)

| 보호할 대상 | 운영 기준 |
|---|---|
| S3 버킷 | 공개 접근 차단, 전송 암호화, 버전 관리, 복구 훈련을 적용한다. 버킷 목록 조회는 필요한 접두사로 제한한다. |
| `terraform.tfstate` | 해당 루트 실행에 필요한 읽기·쓰기만 부여한다. 일반 실행 역할에는 상태 삭제를 허용하지 않는다. |
| `terraform.tfstate.tflock` | S3 네이티브 잠금에는 잠금 객체의 읽기·쓰기·삭제가 필요하다. 공급자 쪽이 읽기 전용인 계획 작업도 잠금을 획득·해제할 수 있어야 한다. |
| KMS 키 | 사용하는 키에 필요한 `Encrypt`, `Decrypt`, `GenerateDataKey` 권한과 키 정책을 점검한다. 다른 환경의 상태를 해독할 수 있는지 별도로 시험한다. |
| 감사 이력 | 대상 버킷과 접두사의 S3 객체 데이터 이벤트를 CloudTrail에 명시적으로 설정한다. 데이터 이벤트는 기본 기록 대상에서 빠지며 별도 요금이 발생할 수 있다. |

[HashiCorp S3 백엔드의 잠금과 IAM 권한](https://developer.hashicorp.com/terraform/language/backend/s3) · [AWS CloudTrail 데이터 이벤트](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)

**기존 DynamoDB 잠금에서 이전할 때** · 신규 설계는 `use_lockfile = true`를 사용한다. DynamoDB 방식은 지원 중단 예정으로 표시돼 있다. 기존 환경은 모든 실행기의 호환 버전과 S3 잠금 권한을 확인하고 두 잠금을 함께 쓰는 기간을 둔다. 같은 상태를 사용하는 모든 실행기가 새 구성으로 초기화된 뒤 DynamoDB 설정을 제거한다. 서로 다른 잠금만 잡는 실행기가 동시에 상태를 쓰는 상황을 피한다. [AWS의 이전 순서](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/backend.html)

## 5. 공통 모듈 변경의 영향을 놓치지 않는 법

경로 필터가 `live/prod/**`만 보면 `modules/orders-queue/**`를 바꾼 PR에서 운영 계획이 빠질 수 있다. 다음과 같이 **코드를 불러오는 관계**와 **출력값을 사용하는 관계**를 따로 관리한다.

| 변경 | 계획 대상 | 적용 시점 |
|---|---|---|
| 개발 큐 루트의 입력 한 개 | 해당 개발 루트 | 개발 검토 직후 |
| 로컬 모듈의 공통 설정 | 직접·간접 호출하는 개발·운영 루트 전부 | 각 루트의 승인이 끝난 뒤 순서대로 |
| 레지스트리에 새 버전 발행 | 모듈 테스트와 대표 소비자 호환성 확인 | 고정 버전을 바꾼 소비자 루트에서만 반영 |
| 큐 ARN이나 SSM 경로 변경 | 생산자와 관련 소비자 | 생산자 적용 후 실제 출력으로 소비자를 다시 계획 |
| 역할·검사 정책·공통 CI 변경 | 그 실행 환경을 사용하는 전체 범위 | 격리된 환경에서 권한과 실패 경로를 검증한 뒤 확대 |

예를 들어 `orders-worker → service-base → queue`처럼 두 단계를 거치면 `queue`의 직접 호출자만 검색해서는 부족하다. 변경 전·후의 의존 관계를 모두 사용해 삭제와 이름 변경도 찾는다. 분석할 수 없는 경로는 자동으로 건너뛰지 않고 범위를 넓히거나 담당자 확인을 요구한다. 영향받는 루트 목록과 계획이 성공한 루트 목록이 일치해야 승인 단계로 넘어간다.

**검토 과제** · 개발과 운영이 같은 로컬 모듈을 호출할 때와 서로 다른 버전을 고정할 때를 비교한다. 공통 모듈의 기본값을 수정하는 PR이 오면 각각 어떤 루트의 계획을 확인해야 할까? [변경관리와 복구](OPERATIONS.md) · [주문 큐 실습](README.md)
