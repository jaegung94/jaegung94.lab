[실습실](../README.md) · [모듈을 나누는 방법](../../02-devops-sre-platform/03-infrastructure-as-code/MODULES.md) · [변경관리](../../02-devops-sre-platform/03-infrastructure-as-code/CHANGE-MANAGEMENT.md) · [상태와 이동](../../02-devops-sre-platform/03-infrastructure-as-code/README.md)

# Terraform으로 AWS 변경을 설계하고 검토하기

| 연습할 판단 | 시작할 곳 | 필요한 환경 |
| --- | --- | --- |
| 서브넷을 늘려도 기존 서버의 경로가 유지될까? | [서브넷 주소 설계](modules/subnet-plan/README.md) → [운영 PR 심사](change-management/README.md) → [배포 리허설](delivery/README.md) | 글로 검토 가능. 코드 시험은 아래 단계별 안내 참고 |
| 삭제가 0건인 계획이라면 주문 처리를 계속할 수 있을까? | [SQS 주문 큐 변경 심사](enterprise/README.md) → [가상 주문 5건](enterprise/evidence/orders.csv) → [검토 기록](enterprise/CHANGE.md) | GitHub에서 풀 수 있다. 입력 시험은 Terraform, 계획 검사는 jq를 사용한다. |

**여러 팀이 함께 운영할 때** [13개 기업의 실제 사례](enterprise/CASES.md)에서 계정 발급과 승인 방식을 비교한다. [루트·모듈·상태 분리](enterprise/ARCHITECTURE.md)와 [변경관리·복구 절차](enterprise/OPERATIONS.md)는 가상의 주문 서비스에 적용한 설계다.

## 서브넷과 S3 송신 경로 설계하기

두 영역에서 배포 파일을 읽는 서비스가 세 번째 영역을 열려 한다. 기존 서버의 주소가 바뀌면 안 되고, 동시에 이전 버전과 신규 버전을 띄울 수 있어야 한다. 배포 역할이 읽을 수 있는 것은 한 버킷의 `releases/` 아래 객체뿐이다. 이 조건을 코드와 실패 시험으로 옮겨 보자.

**완료 조건**은 영역을 추가해도 기존 대역이 유지되는 이유를 설명하고, 주소 부족과 정책 확대를 각각 어느 시험에서 발견할지 짚는 것이다. AWS 계정, 실제 VPC, GPU, 배포 권한을 준비할 필요가 없다.

| 순서 | 코드와 입력 자료 | 어떤 결정을 검증하는가 | 계획 시험 |
| --- | --- | --- | ---: |
| 1 | [subnet-plan](modules/subnet-plan/README.md) · [주소 입력](modules/subnet-plan/tests/addresses.tftest.hcl) | 영역·슬롯 중복, 경계값, 증설 때 기존 대역 유지 | 7개 |
| 2 | [aws-private-paths](modules/aws-private-paths/README.md) · [정책 입력](modules/aws-private-paths/tests/gateway.tftest.hcl) | 서브넷과 테이블 연결, 허용 역할과 경로, 다른 리전 거부 | 4개 |
| 3 | [private-egress](examples/private-egress/README.md) · [조합 입력](examples/private-egress/tests/composition.tftest.hcl) | 같은 키가 주소 계획에서 실제 자원 구성까지 이어지는가 | 2개 |

## 실제 업무 순서로 검토하기

[운영 PR 심사 실습](change-management/README.md)에서 위 모듈을 이용하는 서비스팀의 변경 요청을 받는다. [현재 입력](change-management/inputs/current.tfvars.json.example)과 [첫 제안](change-management/inputs/proposal.tfvars.json.example)을 대조한 뒤 코드 검토와 운영 승인을 각각 판단한다. 계획에 없는 긴급 변경과 적용 도중의 장애가 이어진다. 계정과 CLI 없이도 [변경 기록 양식](change-management/CHANGE.md)을 채울 수 있다.

## 변경을 승인 한 번으로 실행하기

[AWS 배포 리허설](delivery/README.md)에서 첫 제안과 수정안을 비교하고 당직자 승인 뒤 계획이 달라진 상황을 재현한다. Mac에서는 [rehearse.command](delivery/rehearse.command)를 더블 클릭한다. AWS에 연결하지 않는다.

전용 실습 계정을 사용하는 팀은 [플랫폼팀 최초 설정](delivery/SETUP.md)과 [당직자 런북](delivery/RUNBOOK.md)을 나눠 본다. 별도 배포 템플릿은 같은 두 모듈을 사용해 허용된 증설만 진행한다. 아래 모의 시험과 실행 경로가 분리돼 있다.

## 먼저 종이에 그려 보기

```text
기존 VPC의 /16 대역 + 영역별 주소 예산
  └─ subnet-plan
       ├─ headroom → 배포 담당자가 검토할 남은 주소 수
       └─ subnets  → blue / green / amber 각 키에 AZ와 /24 대역
                       └─ aws-private-paths ← 기존 VPC ID, 리전, 버킷, 역할
                            ├─ 서브넷별 전용 라우팅 테이블과 명시적 연결
                            └─ S3 게이트웨이 엔드포인트 한 개와 읽기 정책
```

이 구성은 일반 인터넷 출구, NAT, 실행 서버, IAM 역할, 버킷을 만들지 않는다. ECR API와 레지스트리용 인터페이스 엔드포인트도 없다. 컨테이너 기동에 필요한 [VPC 송신 경로](../../02-devops-sre-platform/02-aws/README.md)와 [ECR의 엔드포인트 요구사항](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html)을 별도로 검토해야 한다.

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

[첫 모듈로 이동](modules/subnet-plan/README.md) · [Terraform 상태와 변경 검토](../../02-devops-sre-platform/03-infrastructure-as-code/README.md)
