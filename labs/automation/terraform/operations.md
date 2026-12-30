[← Automation](../README.md) · [모듈 설계](README.md)

# 내부 API 서버 작업

**SG는 서버에 계속 연결하고, 점검할 때는 ALB 타깃 등록만 바꿉니다.** 예시는 서울 리전의 개발 환경에서 독립 EC2 네 대를 사용합니다.

## AWS 계정 없이 먼저 확인

저장소 최상단에서 Terraform 1.11 이상 2.0 미만과 Python 3으로 실행합니다.

```sh
cd labs/automation/terraform
terraform -chdir=modules/target-selection test
cd envs/dev/internal-api
python3 -B -m unittest discover -s tests -v
terraform init -backend=false -lockfile=readonly
terraform validate
terraform test
```

앞의 두 테스트는 외부 연결 없이 실행됩니다. 마지막 테스트는 AWS 공급자를 내려받은 뒤 가짜 AWS 응답으로 SG와 타깃 그룹을 검증합니다. [PR 검사](../../../.github/workflows/internal-api.yml)에서도 같은 테스트를 실행합니다.

## 보안 그룹 적용

기존 내부 ALB의 전용 SG에서 앱의 TCP 8080으로 들어오는 규칙을 생성합니다. [연결 모듈](modules/server-access/main.tf)은 각 서버의 기본 네트워크 인터페이스(ENI)에 새 SG를 추가합니다.

<details>
<summary>최초 배포 전 확인과 실행</summary>

- **소유권** · [기존 SG 규칙은 합산](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/changing-security-group.html)됩니다. 다른 SG가 이미 넓은 접근을 허용하는지 확인하세요. [ENI 연결 리소스](https://registry.terraform.io/providers/hashicorp/aws/5.100.0/docs/resources/network_interface_sg_attachment)는 다른 코드가 같은 ENI의 전체 SG 목록을 관리할 때 사용하지 않습니다.
- **서버** · 같은 VPC와 ALB 활성 AZ에 배치한 독립 EC2에 `Service=internal-api`, `Environment=dev` 태그를 지정합니다. 두 AZ에 두 대씩 준비하고 `/ready`가 HTTP 200을 반환하는지 확인합니다. Auto Scaling 그룹은 [Standby 절차](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-enter-exit-standby.html)를 사용합니다.
- **접속** · 기존 내부 ALB의 HTTPS 443 리스너, 인증서와 DNS, 전용 송신 SG의 8080 접근, 사용하지 않는 호스트와 우선순위를 확인합니다. 새 규칙은 요청을 바로 전달하므로 기존 인증·접근 통제를 우회할 수 있는 리스너에는 적용하지 않습니다.
- **상태** · 개발 계정의 임시 자격 증명, 버전 관리가 켜진 S3 상태 버킷과 KMS 키를 준비합니다. 기존 네트워크 실습과 상태 키가 다릅니다. ALB와 서버는 별도로 준비해야 합니다.

이후 명령은 모두 `envs/dev/internal-api`에서 실행합니다. 처음 한 번 [상태 저장소](envs/dev/internal-api/backend.hcl.example)와 [환경 입력값](envs/dev/internal-api/terraform.tfvars.example)을 복사하고 예시 값을 교체합니다.

```sh
export AWS_REGION=ap-northeast-2
aws sts get-caller-identity
cp -n backend.hcl.example backend.hcl
cp -n terraform.tfvars.example terraform.tfvars
```

`maintenance_server = null`로 시작합니다.

```sh
terraform init -backend-config=backend.hcl -lockfile=readonly
terraform plan -out=initial.tfplan
terraform show initial.tfplan
```

최초 계획에 SG, 수신 규칙, ENI 연결, 타깃 그룹, 타깃 등록과 리스너 규칙이 포함됩니다. 기존 서버와 ALB의 교체·삭제가 없어야 합니다. 승인한 계획만 아래와 같이 적용합니다. 저장한 계획은 다시 묻지 않고 실행됩니다.

```sh
terraform apply initial.tfplan
terraform output interfaces
sg=$(terraform output -raw security_group_id)
aws ec2 describe-network-interfaces --filters "Name=group-id,Values=$sg" \
  --query 'NetworkInterfaces[].[NetworkInterfaceId,Groups[].GroupId]'
```

각 ENI에 기존 SG와 새 SG가 모두 있는지 대조합니다. 새 규칙의 허용 경로와 다른 출발지의 차단 여부를 확인합니다.

</details>

## 타깃 등록 해제와 재등록

| 단계 | `terraform.tfvars`에서 바꿀 값 | 계획에서 허용할 변경 |
| --- | --- | --- |
| 점검 시작 | `maintenance_server = "api-a1"` | 해당 서버의 타깃 등록 1건 삭제 |
| 서비스 복귀 | `maintenance_server = null` | 같은 서버의 타깃 등록 1건 생성 |

**먼저 현재 상태를 확인합니다.** 등록 목록과 실제 타깃을 비교하고 남은 두 AZ에 정상 서버와 충분한 처리 용량이 있는지 확인합니다. Terraform은 설정상 AZ 수만 검사합니다.

```sh
terraform output members
tg=$(terraform output -raw target_group_arn)
aws elbv2 describe-target-health --target-group-arn "$tg" \
  --query 'TargetHealthDescriptions[].[Target.Id,Target.Port,TargetHealth.State,TargetHealth.Reason]'
```

**한 번에 한 대씩 진행합니다.** 위 표에 맞게 입력을 변경한 뒤 점검 시작은 `drain`, 복귀는 `restore`로 같은 검사를 실행합니다.

```sh
operation=drain
terraform plan -out=change.tfplan &&
  terraform show -json change.tfplan | python3 review.py "$operation" api-a1
```

[검토 도구](envs/dev/internal-api/review.py)는 타깃 그룹, 서버 ID, 포트, 작업 방향과 변경 건수를 확인합니다. 검사가 실패하거나 다른 작업이 진행 중이면 중단합니다. 계획과 현재 상태를 확인한 뒤 적용합니다.

```sh
terraform apply change.tfplan
aws elbv2 describe-target-health --target-group-arn "$tg" \
  --query 'TargetHealthDescriptions[].[Target.Id,Target.Port,TargetHealth.State]'
```

- **해제 후** · `draining` 중에는 서버를 중지하지 않습니다. [기존 요청 처리가 끝나고](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-register-targets.html) 해당 ID와 포트가 목록에서 사라졌으며 나머지 타깃이 정상일 때 작업합니다.
- **복귀 전** · 서버의 `/ready`가 정상인지 확인하고 `maintenance_server = null`, `operation=restore`로 계획·검토·적용을 반복합니다.
- **복귀 후** · [타깃 상태](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/check-target-health.html)가 `healthy`이고 실제 API 호출도 성공해야 다음 서버로 넘어갑니다. 실패하면 다음 작업을 멈추고 해당 서버를 다시 제외할지 판단합니다.
