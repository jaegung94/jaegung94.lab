[jaegung94.lab](../../../README.md)　/　[아키텍처 설계](README.md)　·　**아키텍처 구축**

# 아키텍처 구축

**한 번에 한 단계씩 진행합니다.** 먼저 AWS 계정 없이 전체 설계를 시험합니다. 실제 구축은 개발 계정에서 `step = 1`로 시작합니다.

## 1. 로컬에서 확인

Terraform 1.11 이상 2.0 미만을 사용합니다. 저장소 최상단에서 실행하세요. 첫 초기화에는 공급자를 내려받을 네트워크가 필요합니다.

```sh
cd labs/projects/cloud-portfolio/terraform
terraform fmt -check -recursive
cd environments/dev
terraform init -backend=false -lockfile=readonly
terraform validate
terraform test
```

[테스트](terraform/environments/dev/tests/network.tftest.hcl)는 AWS 응답을 모의합니다. 정상 단계 10개와 잘못된 입력 4개를 확인합니다. 기대 결과는 `14 passed, 0 failed`입니다. [PR 검사](../../../.github/workflows/cloud-portfolio.yml)도 같은 명령을 실행합니다.

## 2. 개발 계정 준비

실제 구축에는 AWS CLI와 Python 3, 개발 전용 계정, 상태와 로그를 보관할 S3 버킷 두 개, KMS 키가 필요합니다. 로그 전송·저장과 KMS 사용에는 비용이 발생할 수 있습니다.

**기존 프로젝트와 별도의 새 상태 경로를 사용하세요.** 이후 명령은 모두 `terraform/environments/dev`에서 실행합니다.

<details>
<summary>처음 한 번만 실행 · 계정 확인과 S3 상태 저장소 연결</summary>

- **계정** — 조직에서 분리한 개발 계정의 [임시 자격 증명](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/security.html)을 사용합니다. 예시의 `commerce-dev`를 자신의 AWS CLI 프로필 이름으로 바꿉니다.
- **주소** — 사내망과 연결 대상 VPC의 주소 대장에서 `10.64.0.0/20`이 비어 있는지 확인합니다. AWS에 이미 존재하는 AZ 두 곳을 선택합니다.
- **상태** — 서울 리전에 버전 관리와 퍼블릭 접근 차단이 켜진 개발용 S3 버킷, KMS 키, 비어 있는 상태 경로를 준비합니다. [S3 백엔드](https://developer.hashicorp.com/terraform/language/backend/s3)의 상태 객체에는 읽기·쓰기, 잠금 객체에는 읽기·쓰기·삭제를 허용합니다. 버킷 목록 조회와 KMS 사용 권한도 필요합니다. 이 실습은 기본 작업 공간에서 `commerce/dev/network/terraform.tfstate`를 사용합니다.
- **로그** — 상태 버킷과 별도로 [Flow Logs 수신 정책](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-s3-permissions.html)이 있는 S3 버킷을 사용합니다. 배포 역할에서 버킷 정책 변경 권한을 제외해 기존 정책을 보호합니다. 조직이 이미 로그 수집을 자동화했다면 중복 생성 여부를 먼저 확인합니다.

이 실습은 위 공용 자원을 이미 갖춘 개발 계정을 가정합니다. 네트워크를 지워도 상태와 로그는 유지됩니다.

```sh
export AWS_PROFILE=commerce-dev
export AWS_REGION=ap-northeast-2
aws sts get-caller-identity
aws ec2 describe-availability-zones --filters Name=state,Values=available \
  Name=zone-type,Values=availability-zone --query 'AvailabilityZones[].ZoneName'
cp -n backend.hcl.example backend.hcl
cp -n terraform.tfvars.example terraform.tfvars
```

[backend.hcl](terraform/environments/dev/backend.hcl.example)에 상태 버킷과 KMS 키 ARN, 허용할 계정 ID를 적습니다. [terraform.tfvars](terraform/environments/dev/terraform.tfvars.example)에 같은 계정 ID와 로그 버킷 ARN, 선택한 AZ를 넣습니다. `client_cidr`의 기본값은 문서용 주소입니다. 실제 접속을 준비할 때 테스트 PC의 공인 IPv4 주소 한 개를 `/32`로 지정합니다. 두 파일과 저장한 계획은 Git에 올리지 않습니다.

```sh
terraform init -backend-config=backend.hcl -lockfile=readonly
```

</details>

## 3. 한 단계씩 구축

`terraform.tfvars`에서 `step = 1`을 확인하고 아래 명령으로 계획을 저장합니다.

```sh
terraform plan -out=next.tfplan &&
  terraform show -json next.tfplan | python3 review.py
```

[검토 도구](terraform/environments/dev/review.py)는 직전 단계에서 한 단계만 진행하는지, 추가 수가 맞는지, 변경·교체·삭제가 없는지 검사합니다. **오류가 나거나 아래 표와 다르면 적용을 멈춥니다.** 팀에서는 동료와 계획을 검토합니다. 저장한 계획을 적용하면 추가 승인 없이 실행됩니다.

| step | 이번에 추가할 내용 | plan 추가 수 | 적용 후 확인 |
| --- | --- | ---: | --- |
| 01 | [VPC와 기본 보안 그룹, 로그](terraform/environments/dev/main.tf) | 3 | DNS 활성화, 기본 보안 그룹 규칙 없음, 로그 상태 `ACTIVE` |
| 02 | [AZ 조회와 주소 계산](terraform/environments/dev/subnets.tf) | 0 | `terraform output address_plan`에 6개 대역 표시 |
| 03 | [public 서브넷](terraform/modules/subnet-tier/main.tf) | 5 | 두 서브넷 모두 아직 인터넷 경로 없음 |
| 04 | [app 서브넷](terraform/environments/dev/subnets.tf) | 5 | public ID 유지, app 전용 테이블 연결 |
| 05 | [db 서브넷](terraform/environments/dev/subnets.tf) | 5 | 서브넷 총 6개, 계층별 테이블 3개 |
| 06 | [IGW와 기본 경로](terraform/environments/dev/subnets.tf) | 2 | `public`에만 `0.0.0.0/0 → IGW` |
| 07 | [ALB 보안 그룹과 수신 규칙](terraform/environments/dev/security.tf) | 2 | 테스트 PC → ALB 443 |
| 08 | [앱 보안 그룹과 송수신 규칙](terraform/environments/dev/security.tf) | 3 | ALB → 앱 8080 |
| 09 | [DB 보안 그룹과 송수신 규칙](terraform/environments/dev/security.tf) | 3 | 앱 → DB 5432 |
| 10 | [DB 서브넷 그룹](terraform/environments/dev/database.tf) | 1 | `commerce-dev-db`에 DB 서브넷 두 개만 포함 |

01의 기본 보안 그룹은 AWS가 생성하고 Terraform이 관리를 인수합니다. 02는 출력만 바뀌므로 리소스 추가 수가 0이어도 적용합니다. 03~05는 매번 서브넷 2개, 테이블 1개, 연결 2개를 추가합니다.

```sh
terraform apply next.tfplan
terraform output
terraform plan -detailed-exitcode
```

마지막 명령 직후 `echo $?`로 확인한 종료 코드가 `0`이면 변경이 없습니다. `1`은 오류, `2`는 추가 차이가 있다는 뜻입니다. 표의 확인 항목까지 통과하면 **step을 1만 올리고 3절을 반복**합니다. 값을 낮추면 후속 리소스가 삭제될 수 있습니다.

<details>
<summary>AWS에서 실제 설정 확인하기</summary>

```sh
vpc=$(terraform output -raw vpc_id)
aws ec2 describe-flow-logs --filter Name=resource-id,Values="$vpc" \
  --query 'FlowLogs[].[FlowLogStatus,DeliverLogsStatus,TrafficType]'
aws ec2 describe-vpc-attribute --vpc-id "$vpc" --attribute enableDnsSupport
aws ec2 describe-vpc-attribute --vpc-id "$vpc" --attribute enableDnsHostnames
aws ec2 describe-subnets --filters Name=vpc-id,Values="$vpc" \
  --query 'Subnets[].[SubnetId,AvailabilityZone,CidrBlock,MapPublicIpOnLaunch]'
aws ec2 describe-route-tables --filters Name=vpc-id,Values="$vpc" \
  --query 'RouteTables[].[RouteTableId,Associations[].SubnetId,Routes[].[DestinationCidrBlock,GatewayId]]'
aws ec2 describe-security-groups --filters Name=vpc-id,Values="$vpc" \
  --query 'SecurityGroups[].[GroupName,GroupId,IpPermissions,IpPermissionsEgress]'
# 10단계 이후
aws rds describe-db-subnet-groups --db-subnet-group-name commerce-dev-db \
  --query 'DBSubnetGroups[0].Subnets[].SubnetIdentifier'
```

AWS가 만든 기본 라우팅 테이블은 실습의 3개와 별도로 보입니다. `terraform output network`의 ID로 대조합니다. 아직 실제 요청을 보낼 서버는 없으므로 통신·장애 전환 시험은 워크로드 배포 후 진행합니다.

</details>

<details>
<summary>모듈 표준과 변경 절차</summary>

| 구분 | 책임 |
| --- | --- |
| [environments/dev](terraform/environments/dev/) | 계정, 상태, 공급자, 공통 태그, 주소 배정과 모듈 연결 |
| [modules/subnet-tier](terraform/modules/subnet-tier/) | AZ별 CIDR을 받아 서브넷 ID와 전용 라우팅 테이블 ID 반환 |
| [modules/sg-link](terraform/modules/sg-link/) | 출발지·목적지 보안 그룹과 TCP 포트 하나를 받아 송신과 수신 규칙을 한 쌍으로 관리 |

모듈마다 `README.md`에 사용법, `versions.tf`에 버전 조건, `variables.tf`에 입력과 검증, `main.tf`에 리소스, `outputs.tf`에 호출자가 사용할 값을 둡니다. 공급자 설정과 `.terraform.lock.hcl`은 실행 루트에 둡니다.

`step`은 이 개발 실습용 입력입니다. 운영 환경에서는 계정·권한·상태를 분리하고 한 번에 검토할 수 있는 단위로 코드를 변경합니다. 문제가 생기면 직전 변경을 되돌리는 PR을 만들고 새 계획에서 영향 범위를 다시 확인합니다.

[AWS 코드 구조](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html) · [상태 관리](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/backend.html) · [테스트](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/best-practices-for-testing.html) · [작은 변경의 원칙](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_dev_integ_freq_sm_rev_chg.html) · [Terraform 작업 흐름](https://developer.hashicorp.com/terraform/intro/core-workflow)

</details>

<details>
<summary>실습 종료 후 정리</summary>

다른 서비스에서 참조하는 리소스가 없는지 확인합니다. 계획에 개발 실습 리소스만 포함되어 있는지 검토하고, 확인한 경우에만 마지막 명령을 실행합니다.

```sh
aws sts get-caller-identity
terraform plan -destroy -out=cleanup.tfplan
terraform show cleanup.tfplan
```

```sh
terraform apply cleanup.tfplan
```

</details>
