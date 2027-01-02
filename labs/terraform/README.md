[실습실](../README.md) · [모듈을 나누는 방법](../../02-devops-sre-platform/03-infrastructure-as-code/MODULES.md) · [변경관리](../../02-devops-sre-platform/03-infrastructure-as-code/CHANGE-MANAGEMENT.md) · [상태와 이동](../../02-devops-sre-platform/03-infrastructure-as-code/README.md)

# AWS Terraform 모듈 설계 실습

서울 리전의 기존 VPC에 배포 파일을 읽는 사설 경로를 마련한다. 처음에는 가용 영역 두 곳에 만들고, 나중에 세 번째 영역을 추가해도 기존 주소와 접근 범위가 유지돼야 한다. 이번에 설계할 것은 **같은 모듈을 여러 환경에서 재사용하면서도 한 환경의 변경이 다른 환경에 반영되지 않는 구조**다.

먼저 아래 네 항목의 설계안을 작성한다. 각 단계에서 자신의 선택을 저장소의 구현과 대조한다. 코드와 가상 자료만으로 끝낼 수 있다. 실제 계정, 자격 증명, 원격 상태와 배포 권한은 필요 없다.

| 제출할 설계 결과 | 직접 결정할 내용 |
| --- | --- |
| 디렉터리 구조도 | 재사용할 코드, 실행할 루트, 환경별 값, 시험을 각각 어디에 둘까? |
| 변수와 출력 명세 | 서비스팀이 바꿀 값과 플랫폼팀이 관리할 값은 무엇인가? 잘못된 입력은 어디서 거절할까? |
| 상태 관리표 | 환경별 계정·상태 키·잠금·쓰기 역할을 어떻게 분리할까? |
| CI/CD 흐름과 판정 | 어느 검사가 변경을 막고, 누가 어떤 계획을 승인하며, 적용 후 무엇을 확인할까? |

## 1. 디렉터리와 모듈의 책임 나누기

Terraform을 실행하는 디렉터리가 **루트 모듈**이다. 루트가 불러 쓰는 코드가 자식 모듈이다. 아래는 이 저장소에 있는 파일을 용도별로 줄여 그린 것이다. `labs/terraform/` 자체에서 모든 하위 폴더를 한꺼번에 실행하지 않는다.

```text
labs/terraform/
├── modules/
│   ├── subnet-plan/                주소와 남은 용량 계산
│   │   └── tests/addresses.tftest.hcl
│   └── aws-private-paths/          서브넷·경로·S3 정책
│       └── tests/gateway.tftest.hcl
├── examples/private-egress/       두 모듈을 조합하는 서울 리전 루트
│   ├── versions.tf                Terraform과 AWS 공급자 버전
│   ├── variables.tf               network, zones의 자료형
│   ├── main.tf                    공급자와 두 모듈의 연결
│   ├── outputs.tf                 호출자가 사용할 공개 결과
│   └── tests/composition.tftest.hcl
├── change-management/             PR 입력과 가상 계획 비교
├── delivery/                      모의 리허설과 별도 배포 예시
└── enterprise/                    독립 실습 · 주문 큐와 조직 설계
```

[주소 계산 모듈](modules/subnet-plan/README.md)에는 AWS 자원이 없다. 주소 부족은 계정 접근 전에 찾을 수 있다. [AWS 경로 모듈](modules/aws-private-paths/README.md)은 같은 키로 생성하고 연결해야 하는 자원을 함께 관리한다. VPC와 버킷, 읽기 역할은 이미 존재하며 소유자가 다르다. 그래서 루트는 식별자만 받는다. [모듈 조합 원칙](https://developer.hashicorp.com/terraform/language/modules/develop/composition)과 [AWS 코드 구성 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html)을 참고해 경계를 검토한다.

**직접 해 볼 일**은 네트워크팀이 VPC를 교체하는 경우와 서비스팀이 영역 하나를 추가하는 경우를 구조도에 각각 표시하는 것이다. 두 요청이 같은 사람의 승인과 같은 상태 파일을 필요로 하는지 설명해 본다.

## 2. 변수를 정하고 루트에서 연결하기

[루트 입력](examples/private-egress/variables.tf)은 기본값이 없는 두 변수다. 아래는 [조합 시험](examples/private-egress/tests/composition.tftest.hcl)의 첫 입력을 변수 값 파일 형식으로 옮긴 예다. 식별자는 모두 가상이다. 저장소에 이 파일을 추가하거나 실제 배포에 사용하지 않는다.

```hcl
network = {
  id              = "vpc-00000000000000000"
  cidr            = "10.42.0.0/16"
  bucket          = "example-lab-artifacts"
  reader_role_arn = "arn:aws:iam::000000000000:role/example-reader"
}

zones = {
  blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 180, surge_ips = 40, reserve_ips = 20 }
  green = { az = "ap-northeast-2c", slot = 20, steady_ips = 200, surge_ips = 31, reserve_ips = 20 }
}
```

| 입력 | 예시 소유자와 변경 경로 | 검증 위치와 한계 |
| --- | --- | --- |
| `network` · 네 문자열을 묶은 `object` | 플랫폼팀이 VPC ID·대역, 버킷 이름과 읽기 역할을 함께 관리 | 루트가 자료형을, 자식 모듈이 형식과 대역을 검사한다. VPC ID와 실제 대역의 일치는 별도 조회가 필요하다. |
| `zones` · 논리 키별 `map(object(...))` | 서비스팀이 영역과 주소 수요를 제출하고 네트워크팀이 슬롯을 검토 | [주소 입력 검증](modules/subnet-plan/variables.tf)에서 영역·슬롯 중복과 주소 부족을 거절한다. 기존 키의 슬롯 변경은 이전 입력과 비교해야 잡힌다. |
| 리전 · `local.region` | 서울 전용 루트에서 공급자와 모듈에 같은 값을 전달 | [자원 생성 전 조건](modules/aws-private-paths/main.tf)으로 AZ 이름의 리전 부분을 검사한다. 임의 리전을 받는 입력은 없다. |

[변수 설정 방식](https://developer.hashicorp.com/terraform/language/values/variables)도 실행 경로에 따라 구분한다.

- **설계 시험**에서는 `tests/*.tftest.hcl`의 `variables`와 각 `run`의 재정의가 입력이다. `zones`를 바꿀 때 기존 키까지 포함한 전체 맵을 준다.
- **PR 심사**의 [기존 입력](change-management/inputs/current.tfvars.json.example)과 [첫 제안](change-management/inputs/proposal.tfvars.json.example)은 비교용 문서다. 확장자가 `.example`인 파일은 루트에 자동으로 적용되지 않는다.
- **비공개 실습 계정용 예시**에서는 [실행기](delivery/deploy.py)가 보호된 `LAB_NETWORK`와 PR로 검토한 [zones.json](delivery/zones.json)을 임시 루트의 `input.auto.tfvars.json`으로 조합한다. 루트와 자식 디렉터리에 별도 변수 파일을 넣으면 실행기가 중단한다.

이 모듈에서는 `10.0.0.0/8` 안의 정렬된 /16을 받고 `slot`에 0부터 255까지의 정수를 쓴다. 영역 이름과 슬롯은 각각 중복될 수 없다. 슬롯 하나에 /24 하나를 배정하므로 일반적인 [AWS 서브넷 예약 주소](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) 다섯 개를 빼면 251개를 쓸 수 있다. /16과 /24는 이 실습에서 선택한 크기다.

### 먼저 종이에 그려 보기

[루트 main.tf](examples/private-egress/main.tf)의 두 모듈 호출을 아래 그림과 대조한다. `module.plan`이 주소 계산을, `module.paths`가 AWS 구성 생성을 맡는다.

```text
기존 VPC의 /16 대역 + 영역별 주소 예산
  └─ subnet-plan
       ├─ headroom → 배포 담당자가 검토할 남은 주소 수
       └─ subnets  → blue / green / amber 각 키에 AZ와 /24 대역
                       └─ aws-private-paths ← 기존 VPC ID, 리전, 버킷, 역할
                            ├─ 서브넷별 전용 라우팅 테이블과 명시적 연결
                            └─ S3 게이트웨이 엔드포인트 한 개와 읽기 정책
```

`module.plan`은 `var.network.cidr`와 `var.zones`를 받는다. 그 결과인 `module.plan.subnets`가 `module.paths`의 입력이다. 실제 코드에서 기존 VPC ID, 리전, 버킷과 역할이 각각 어느 변수에서 오는지 표시한다.

[루트 출력](examples/private-egress/outputs.tf)에는 `subnets`, `spare_ips`, `paths`가 있다. 자식이 반환하는 `endpoint_id`는 루트에서 공개하지 않는다. 다른 팀이 쓸 값만 공개하면 내부 구현을 바꿀 때 함께 고칠 소비자가 줄어든다.

## 3. 서브넷과 S3 송신 경로 설계하기

기존 두 항목을 유지한 채 아래 한 줄을 `zones`에 추가한다고 가정한다. `steady_ips`는 평소 점유, `surge_ips`는 교체 중 추가 점유, `reserve_ips`는 남길 주소 수다.

```hcl
amber = { az = "ap-northeast-2b", slot = 30, steady_ips = 70, surge_ips = 20, reserve_ips = 10 }
```

1. [주소 계산](modules/subnet-plan/main.tf)을 따라 세 키의 /24 대역과 잔여 주소를 적는다. `green`의 추가 점유가 31에서 32로 바뀌면 어떻게 될까?
2. [조합 예제](examples/private-egress/README.md)에서 새 키를 추가했을 때 늘어나는 AWS 자원과, 기존 자원 중 설정이 바뀌는 것을 따로 적는다.
3. [첫 제안](change-management/inputs/proposal.tfvars.json.example)의 `green` 값을 대조한다. 변수 검증만으로 이 변경을 거절할 수 있을까?

<details>
<summary>주소, Terraform 자원 주소와 계획 비교하기</summary>

| 키 | 계획 대역 | 여유 | 판단 |
| --- | --- | ---: | --- |
| blue | `10.42.10.0/24` | 11 | 기존 값 유지 |
| green | `10.42.20.0/24` | 0 | 251개에 꼭 맞는다. 추가 점유를 32로 올리면 252개라 거절한다. |
| amber | `10.42.30.0/24` | 151 | 새 대역과 실제 VPC의 다른 대역이 겹치지 않는지 별도로 확인한다. |

[`for_each`](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)는 키를 자원 주소에 쓴다. `module.paths.aws_subnet.private["green"]`의 이름이 유지돼도 슬롯을 21로 바꾸면 대역은 `10.42.21.0/24`로 달라진다. 반대로 같은 대역에서 키만 바꿔도 Terraform의 주소가 달라진다. 첫 제안은 기존 슬롯까지 바꿔 보류한다. 수정안은 20을 유지한다.

키별로 서브넷, 테이블, 연결이 하나씩 있다. 공통 엔드포인트는 하나라서 선언 수는 7개에서 10개가 된다. [수정안의 가상 계획 발췌](change-management/evidence/plan-fragment.json)에는 생성 3건 외에 엔드포인트 갱신 1건도 있다. 새 테이블 ID가 미정이므로 적용 후 실제 연결 집합까지 대조해야 한다.

</details>

이 구성은 일반 인터넷 출구, NAT, 실행 서버, IAM 역할, 버킷을 만들지 않는다. ECR API와 레지스트리용 인터페이스 엔드포인트도 없다. 컨테이너 기동에 필요한 [VPC 송신 경로](../../02-devops-sre-platform/02-aws/README.md)와 [ECR의 엔드포인트 요구사항](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html)을 별도로 검토해야 한다.

## 4. 상태를 나누고 소유자를 정하기

[Terraform 상태(state)](https://developer.hashicorp.com/terraform/language/state)는 코드의 자원 주소와 실제 객체의 관계를 기억한다. 이 예제에서는 `module.plan`과 `module.paths`를 하나의 루트에서 함께 계획한다. 자식 디렉터리가 둘이어도 같은 루트 실행에 속한다. 주소 계산에는 따로 잠글 AWS 객체가 없다.

아래 첫 행은 [배포 예시의 실제 설정](delivery/SETUP.md)이다. 나머지는 환경을 늘릴 때 학습자가 작성할 **확장 설계 예시**다. 공개 조합 예제에는 원격 백엔드가 선언돼 있지 않다.

| 대상 | 루트와 상태 키 | 예시 소유권 |
| --- | --- | --- |
| 별도 실습 계정 | 임시 `examples/private-egress` → `lab/private-egress/terraform.tfstate` | 실습 계획·적용 역할 분리 |
| 개발 계정 | `live/dev/private-egress` → `dev/ap-northeast-2/private-egress/terraform.tfstate` | 개발 전용 역할, 개발 상태 버킷 |
| 운영 계정 | `live/prod/private-egress` → `prod/ap-northeast-2/private-egress/terraform.tfstate` | 운영 전용 역할, 별도 버킷과 승인자 |

확장안에서는 두 루트가 같은 모듈 판본을 호출하되 계정·입력·상태·실행 권한을 각각 고정한다. 공용 VPC는 네트워크팀 루트가 소유한다. 서비스 루트에는 필요한 ID와 대역만 전달한다. 반대로 같은 엔드포인트의 테이블 목록을 영역별 상태에서 각각 관리하면 한쪽이 다른 쪽의 연결을 지울 수 있다. 이 목록은 한 루트에 둔다.

- **저장과 잠금**. 비공개 예시는 Terraform 1.15.3에서 임시 `backend.tf.json`을 만들고 [S3 백엔드](https://developer.hashicorp.com/terraform/language/backend/s3)의 `default` 작업 공간, `use_lockfile`, 암호화와 허용 계정을 설정한다. 상태 버킷은 버전 관리하고 계획 버킷과 서비스 파일 버킷을 분리한다.
- **쓰기 권한**. 계획 역할은 상태를 읽고 잠금 객체를 다룬다. 적용 역할만 상태 본문도 쓴다. `.tflock`은 동시 쓰기를 조정하고, `.terraform.lock.hcl`은 공급자 선택과 체크섬을 기록한다. 두 파일의 역할이 다르다.
- **복구**. 잠금이 남으면 같은 상태를 쓰는 실행과 소유자부터 확인한다. 일부만 적용됐다면 실제 AWS 객체와 상태, 마지막 성공 기록을 대조하고 남은 변경을 새로 계획한다. 이전 상태 파일로 덮어써도 생성된 자원이 사라지지는 않는다.

## 5. CI/CD에서 검토한 변경만 통과시키기

이 설계에서 지속적 통합(CI)은 코드가 합쳐지기 전에 입력과 시험을 검사한다. 지속적 제공(CD)은 환경별로 검토한 계획을 승인 후 적용할 수 있게 준비한다.

이 저장소의 [공개 워크플로](../../.github/workflows/egress-rehearsal.yml)는 수동으로 시작하는 Python 모의 리허설이다. 아래의 PR 검사와 환경별 승격은 **설계 과제**다. [별도 배포 템플릿](delivery/egress.yml.example)은 비공개 실습 계정 한 곳을 위한 참고 구현이다.

| 단계 | 담당자와 입력 | 통과 근거와 중단 조건 |
| --- | --- | --- |
| PR 검사(CI) | 작성자가 변경한 입력·모듈·시험을 제출 | 운영 권한이 없는 실행기에서 형식, 초기화, 정적 검증, 아래 13개 시험과 기존 키 차이를 확인한다. 변수 검증을 통과한 슬롯 변경도 차단한다. |
| 코드 검토 | 네트워크 검토자가 모듈, 정책, 공급자 잠금 파일과 영향받는 루트를 대조 | 공통 모듈 변경이면 사용하는 모든 환경의 영향을 검토한다. 정책 확대나 기존 대역 변경은 별도 승인 범위다. |
| 병합 후 계획 | 보호된 커밋에서 환경별 계획 역할로 실행 | 계정·상태 키·입력·커밋·계획 식별값을 묶는다. 개발 검증을 거쳐 운영에서 별도 계획을 만든다. 환경 사이에 계획 파일을 복사하지 않는다. |
| 승인과 적용(CD) | 당직자가 해당 환경의 변경 요약과 복구 가능 여부를 확인 | 승인 대상과 현재 입력·상태가 달라졌으면 중단하고 새 계획을 검토한다. 적용 역할은 승인한 저장 계획만 사용한다. |
| 사후 검증 | 실행기가 재계획과 연결 상태를 대조하고 서비스팀이 경로를 시험 | 기존 두 영역과 새 영역에서 허용한 읽기는 성공하고 비대상 접근은 계속 거부돼야 한다. 확인 전에는 트래픽 전환을 보류한다. |

[자동화 실행 지침](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform)에 따라 [저장 계획](https://developer.hashicorp.com/terraform/cli/commands/plan)은 보호한다. 비공개 예시는 계획 원본을 버전 관리하는 S3에 두고 [승인 조건](delivery/policy.py)에 30분 기한을 둔다. 재검사 계획은 비교에만 쓴다. 실제 파일 읽기는 이 실행기가 검증하지 않는다.

### 직접 판정하기

- [수정안의 가상 계획](change-management/evidence/plan-fragment.json)을 승인한 뒤 누군가 엔드포인트를 바꿨다. 재검사 계획의 변경 건수만 같다면 적용할 수 있을까?
- 적용 도중 서브넷과 테이블만 생겼다. 누가 어떤 자료로 남은 작업을 결정해야 할까?

[변경 기록 양식](change-management/CHANGE.md)에 답을 적고 [운영 PR 심사](change-management/README.md)와 [당직자 런북](delivery/RUNBOOK.md)을 비교한다. 승인 이후 계획 내용이 바뀌면 새 승인이 필요하다. 일부 적용된 계획을 그대로 다시 실행하지 않는다.

## 6. 설계를 시험으로 확인하기

| 순서 | 코드와 입력 자료 | 어떤 결정을 검증하는가 | 계획 시험 |
| --- | --- | --- | ---: |
| 1 | [subnet-plan](modules/subnet-plan/README.md) · [주소 입력](modules/subnet-plan/tests/addresses.tftest.hcl) | 영역·슬롯 중복, 경계값, 증설 때 기존 대역 유지 | 7개 |
| 2 | [aws-private-paths](modules/aws-private-paths/README.md) · [정책 입력](modules/aws-private-paths/tests/gateway.tftest.hcl) | 서브넷과 테이블 연결, 허용 역할과 경로, 다른 리전 거부 | 4개 |
| 3 | [private-egress](examples/private-egress/README.md) · [조합 입력](examples/private-egress/tests/composition.tftest.hcl) | 같은 키가 주소 계획에서 실제 자원 구성까지 이어지는가 | 2개 |

주소 모듈의 `insert_earlier_key`는 의도적으로 슬롯 0을 쓴다. 조합 시험의 `three_paths`는 승인할 슬롯 30을 쓴다. 모의 시험이 외부 제안 파일을 자동으로 읽지는 않는다. 입력 차이 검사와 모듈 회귀 시험을 모두 설계해야 한다.

### 설계안 대조 · 세 번째 영역을 추가하는 PR

다음은 앞에서 만든 네 가지 결과를 한 변경으로 연결한 **가상 검토 기록**이다. 개발·운영 디렉터리는 4단계의 확장안에만 있다. 실제 저장소에서는 [영역 목록](delivery/zones.json)과 [조합 시험](examples/private-egress/tests/composition.tftest.hcl)을 읽으며 비교한다.

| 검토 항목 | 기록 예시 |
| --- | --- |
| 변경 경로 | 개발 루트의 환경 입력에 `amber`를 추가한다. 모듈과 VPC 소유 루트는 변경하지 않는다. |
| 입력 판정 | `green.slot = 21`인 첫 제안은 기존 대역 변경이 섞여 반려한다. 수정안은 20을 유지하고 `amber.slot = 30`만 추가한다. |
| 상태와 권한 | 개발 계정의 계획 역할로 개발 버킷의 `dev/ap-northeast-2/private-egress/terraform.tfstate`만 읽는다. 운영 키가 보이면 적용 전 중단한다. |
| 검토와 승격 | 동료가 대역과 공통 정책을 검토한다. 실행 시작자와 다른 승인자가 생성 3건과 갱신 1건의 대상까지 대조한다. 개발에서 경로를 확인한 뒤 운영 입력으로 별도 계획을 심사한다. |
| 종결과 실패 | 세 키의 서브넷·테이블 연결과 허용·거부 결과를 기록한다. 확인이 안 되면 신규 경로를 사용하지 않고 실제 자원과 상태의 차이를 다음 검토자에게 넘긴다. |

이제 변경 대상을 **모듈의 공통 읽기 정책**으로 바꿔 본다. 어느 루트에서 검사를 다시 해야 하는가? 같은 판본을 채택한 모든 루트가 검토 대상이다. 환경마다 계정·버킷·역할과 상태가 다르므로 한 곳의 계획만으로 나머지 접근 범위를 판단할 수 없다.

## 네트워크 예제 실행하기

CLI 범위는 Terraform 1.7 이상 2.0 미만이다. AWS 예제 루트는 `hashicorp/aws` 5.100.0으로 고정했고, 재사용 모듈은 5.100.0 이상 6.0 미만을 허용한다. 실제 배포용 상태나 자격증명이 없는 별도 작업 사본을 사용한다. 아래 경로는 저장소 루트를 기준으로 한다.

### 외부 공급자 없는 첫 단계

```sh
terraform -chdir=labs/terraform/modules/subnet-plan fmt -check -recursive
terraform -chdir=labs/terraform/modules/subnet-plan validate -no-color
terraform -chdir=labs/terraform/modules/subnet-plan test -no-color
```

첫 모듈에는 자원, 데이터 조회, 외부 공급자 또는 하위 모듈이 없다. [형식 검사](https://developer.hashicorp.com/terraform/cli/commands/fmt)는 이미 형식이 맞으면 출력 없이 성공하고 불일치하면 파일명을 표시한다. [정적 검증](https://developer.hashicorp.com/terraform/cli/commands/validate)의 일반적인 성공 문구는 `Success! The configuration is valid.`다. 입력 조합마다 검증식을 확인하는 것은 [시험 명령](https://developer.hashicorp.com/terraform/cli/commands/test)의 역할이다.

### 공급자 스키마가 필요한 두 단계

[모의 공급자](https://developer.hashicorp.com/terraform/language/tests/mocking)를 사용해 AWS API 호출을 대체한다. AWS 공급자 자체의 스키마는 필요하다. [초기화](https://developer.hashicorp.com/terraform/cli/commands/init)는 모듈을 해석하고 로컬에 공급자가 없으면 다운로드하며 `.terraform/`과 잠금 파일을 만들 수 있다. 다운로드할 수 없는 환경에서는 코드와 시험 자료만 비교해도 된다. `-backend=false`는 백엔드 초기화만 건너뛴다.

```sh
terraform -chdir=labs/terraform/modules/aws-private-paths init -backend=false -input=false
terraform -chdir=labs/terraform/modules/aws-private-paths validate -no-color
terraform -chdir=labs/terraform/modules/aws-private-paths test -no-color
terraform -chdir=labs/terraform/examples/private-egress init -backend=false -input=false
terraform -chdir=labs/terraform/examples/private-egress validate -no-color
terraform -chdir=labs/terraform/examples/private-egress test -no-color
```

초기화 단계의 다운로드·캐시 메시지는 OS와 로컬 미러에 따라 달라진다. 공급자를 가져오지 못한 오류는 정책 검증 실패와 분리한다. 이 실습에서는 `apply`나 별도의 실제 `plan`을 실행할 필요가 없다. 모의 공급자는 테스트 파일 안에서만 적용된다. [Terraform 테스트](https://developer.hashicorp.com/terraform/language/tests)는 기본적으로 실제 자원을 만들 수 있으므로 다른 파일을 추가할 때도 각 `run`의 `command = plan`과 AWS 시험의 `mock_provider`를 확인한다.

## 출력 읽기

[HashiCorp의 테스트 출력 예시](https://developer.hashicorp.com/terraform/tutorials/configuration-language/test)를 따른 **예상 형식**이다. 실행 로그를 수집한 결과가 아니다. CLI 버전에 따라 파일 준비·정리 문구와 들여쓰기가 달라질 수 있다.

```text
  run "baseline"... pass
  run "insert_earlier_key"... pass
```

전체 통과 시 각 디렉터리의 마지막 요약은 차례로 `Success! 7 passed, 0 failed.`, `Success! 4 passed, 0 failed.`, `Success! 2 passed, 0 failed.` 형태다. `expect_failures`를 사용한 시험은 지정된 입력이나 조건이 기대대로 거절돼야 통과한다. 형식 오류나 다른 사유의 실패는 통과 근거가 될 수 없다.

## 두 번째 검토자가 할 일

1. 첫 모듈의 `green`에 주소 하나를 더 요구한다. 251개와 252개의 차이가 어디서 드러나는지 찾는다.
2. 엔드포인트의 리소스 경로가 버킷 전체로 바뀌는 변경을 가정한다. 정책의 어느 비교식에서 발견하는지 표시한다.
3. 연결 객체의 수가 맞아도 잘못된 테이블 ID를 붙일 수 있는지 검토한다. 계획에서 아직 모르는 값과 적용 후 별도로 확인해야 할 값을 나눈다.

원본과 다른 실험은 별도 사본에서 진행한다. 마치면 바꾼 시험 입력과 원본의 차이를 검토한다. 실제 인프라가 생성되지 않는 이 절차에는 클라우드 자원 삭제 단계가 없다.

## 이어서 할 실습

### 변경을 승인 한 번으로 실행하기

[AWS 배포 리허설](delivery/README.md)에서 첫 제안과 수정안을 비교하고 당직자 승인 뒤 계획이 달라진 상황을 재현한다. Mac에서는 [rehearse.command](delivery/rehearse.command)를 더블 클릭한다. AWS에 연결하지 않는다.

전용 실습 계정을 사용하는 팀은 [플랫폼팀 최초 설정](delivery/SETUP.md)과 [당직자 런북](delivery/RUNBOOK.md)을 나눠 본다. 별도 배포 템플릿은 같은 두 모듈을 사용해 허용된 증설만 진행한다. 앞에서 살펴본 모의 시험과 실행 경로가 분리돼 있다.

### 별도 주제 · 주문 큐와 조직 설계

[SQS 주문 큐 변경 심사](enterprise/README.md)에서는 삭제가 0건이어도 대기 중인 주문이 사라질 수 있는지 [가상 주문 5건](enterprise/evidence/orders.csv)과 [검토 기록](enterprise/CHANGE.md)으로 판단한다. 입력 시험에는 Terraform, 계획 검사에는 jq가 필요하다.

**여러 팀이 함께 운영할 때** [13개 기업의 실제 사례](enterprise/CASES.md)에서 계정 발급과 승인 방식을 비교한다. [루트·모듈·상태 분리](enterprise/ARCHITECTURE.md)와 [변경관리·복구 절차](enterprise/OPERATIONS.md)는 가상의 주문 서비스에 적용한 설계다.

[첫 모듈로 이동](modules/subnet-plan/README.md) · [Terraform 상태와 변경 검토](../../02-devops-sre-platform/03-infrastructure-as-code/README.md)
