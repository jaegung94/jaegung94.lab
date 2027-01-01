[← Automation](../README.md) · [서비스 모듈 설계](services/README.md) · [변경 관리와 배포](changes.md)

# 서버 점검과 복귀

패치를 앞둔 서버가 파일 업로드 요청을 처리하고 있다고 생각해 봅시다. 지금 앱을 내리면 사용자는 거의 다 보낸 파일을 처음부터 다시 올려야 할 수 있습니다. 그렇다고 요청이 저절로 끊길 때까지 기다리면 다음 사용자가 또 들어옵니다. 그래서 **새 요청을 먼저 다른 서버로 보내고, 이미 받은 요청을 마칠 시간을 줍니다.** 이 과정을 드레이닝이라고 합니다.

[서울 리전의 내부 API](envs/dev/internal-api/README.md)에는 두 가용 영역에 독립 EC2가 두 대씩 있습니다. 이 중 `api-a1` 한 대를 점검하겠습니다. 애플리케이션 로드 밸런서(ALB)에서 이 서버의 등록만 해제하고, 복귀할 때 필요한 네트워크 설정은 유지합니다.

이미 네 대가 연결돼 있다면 [점검 전 확인](#타깃-등록-해제와-재등록)부터 시작하세요. 아래 AWS 명령과 Terraform 적용 명령은 실제 계정에 접근합니다.

<details>
<summary>AWS 계정 없이 먼저 확인</summary>

저장소 최상단에서 Terraform 1.11 이상 2.0 미만과 Python 3으로 실행합니다.

```sh
cd automation/terraform
terraform -chdir=modules/target-selection test
cd envs/dev/internal-api
python3 -B -m unittest discover -s tests -v
terraform init -backend=false -lockfile=readonly
terraform validate
terraform test
```

앞의 두 테스트는 외부 연결 없이 실행됩니다. 마지막 테스트는 AWS 공급자를 내려받은 뒤 모의 AWS 응답으로 SG와 타깃 그룹을 검증합니다. [PR 검사](../../.github/workflows/internal-api.yml)에서도 같은 테스트를 실행합니다.

</details>

## 보안 그룹 적용

기존 내부 ALB의 전용 보안 그룹(SG)에서 앱의 TCP 8080으로 들어오는 규칙을 생성합니다. [연결 모듈](modules/server-access/main.tf)은 각 서버의 기본 네트워크 인터페이스(ENI)에 새 SG를 추가합니다.

<details>
<summary>최초 배포 전 확인과 실행</summary>

- **소유권** · [기존 SG 규칙은 합산](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/changing-security-group.html)됩니다. 다른 SG가 이미 넓은 접근을 허용하는지 확인하세요. [ENI 연결 리소스](https://registry.terraform.io/providers/hashicorp/aws/5.100.0/docs/resources/network_interface_sg_attachment)는 다른 코드가 같은 ENI의 전체 SG 목록을 관리할 때 사용하지 않습니다.
- **서버** · 같은 VPC와 ALB 활성 AZ에 배치한 독립 EC2에 `Service=internal-api`, `Environment=dev` 태그를 지정합니다. 두 AZ에 두 대씩 준비하고 `/ready`가 HTTP 200을 반환하는지 확인합니다. Auto Scaling 그룹은 [Standby 절차](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-enter-exit-standby.html)를 사용합니다.
- **접속** · 기존 내부 ALB의 HTTPS 443 리스너, 인증서와 DNS, 전용 송신 SG의 8080 접근, 사용하지 않는 호스트와 우선순위를 확인합니다. 새 규칙은 요청을 바로 전달하므로 기존 인증·접근 통제를 우회할 수 있는 리스너에는 적용하지 않습니다.
- **상태** · 개발 계정의 임시 자격 증명, 버전 관리가 켜진 S3 상태 버킷과 KMS 키를 준비합니다. 기존 네트워크 실습과 상태 키가 다릅니다. ALB와 서버는 별도로 준비해야 합니다.

이후 명령은 모두 `automation/terraform/envs/dev/internal-api`에서 실행합니다. 처음 한 번 [상태 저장소](envs/dev/internal-api/backend.hcl.example)와 [환경 입력값](envs/dev/internal-api/terraform.tfvars.example)을 복사하고 예시 값을 교체합니다.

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

각 ENI에 기존 SG와 새 SG가 모두 있는지 대조합니다. ALB를 통한 요청은 성공하고 허용하지 않은 출발지에서는 8080으로 직접 접속할 수 없는지 확인합니다.

</details>

## 타깃 등록 해제와 재등록

이후 명령은 같은 셸에서 `automation/terraform/envs/dev/internal-api`를 작업 폴더로 두고 실행합니다. 먼저 `terraform output members`에서 `api-a1`의 인스턴스 ID를 기록합니다. 등록을 해제하면 이 출력에서도 이름이 빠지므로 지금 확인해 두는 편이 좋습니다.

```sh
export AWS_REGION=ap-northeast-2
aws sts get-caller-identity
terraform output members
tg=$(terraform output -raw target_group_arn)
check_api_targets() {
  aws elbv2 describe-target-health --target-group-arn "$tg" \
    --query 'TargetHealthDescriptions[].[Target.Id,Target.Port,TargetHealth.State,TargetHealth.Reason]' \
    --output table
}
check_api_targets
```

Terraform 출력은 마지막으로 기록한 등록 목록이고, AWS 응답은 지금 ALB가 관찰한 상태입니다. 네 대의 ID와 포트가 일치하고 모두 `healthy`인지 확인합니다. 예를 들어 같은 영역의 `api-a2`가 이미 비정상이라면 `api-a1`까지 뺄 때 그 영역에서 정상적으로 요청을 받을 서버가 사라집니다. 이때는 점검을 미룹니다.

최근 요청량과 응답 시간도 봅니다. 초당 400건을 네 대가 고르게 처리했다면 한 대당 100건입니다. 세 대가 같은 부하를 나누면 평균 약 133건으로 늘어납니다. 한 대당 120건을 넘기면서 지연이 급격히 늘던 서비스라면, 네 대가 모두 정상이어도 지금 한 대를 빼기는 어렵습니다. 실제 분산은 고르지 않을 수 있으니 가장 바쁜 서버도 확인합니다.

### 새 요청을 끊는 단계

`terraform.tfvars`에서 `server_ids` 네 항목은 그대로 두고 `maintenance_server = "api-a1"`로 바꿉니다.

```sh
terraform plan -out=drain.tfplan &&
  terraform show -json drain.tfplan | python3 review.py drain api-a1
```

[검토 도구](envs/dev/internal-api/review.py)가 출력한 ID를 앞서 기록한 값과 비교합니다. `terraform show drain.tfplan`에서 기존 그룹의 TCP 8080 타깃 등록 한 건만 삭제되는지 봅니다. 검사 실패, 다른 변경, 동시 작업 중 하나라도 발견하면 중단합니다. [승인 절차](changes.md#배포-절차)를 마친 뒤에만 적용합니다.

```sh
terraform apply drain.tfplan
check_api_targets
```

### 서버를 내려도 되는 시점

[타깃 그룹 설정](modules/http-targets/main.tf)의 등록 해제 지연 시간은 300초입니다. [AWS의 드레이닝 동작](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)에 따르면 실제 요청이 끝나도 잠시 `draining`으로 표시될 수 있습니다. 반대로 300초가 지났다는 사실만으로 긴 업로드가 정상 완료됐다고 단정할 수도 없습니다.

`check_api_targets`를 다시 실행하고 앱의 진행 중인 요청 수와 로그를 함께 봅니다. 해당 ID와 포트가 등록 목록에서 사라지고 기존 요청 처리가 끝났으며 남은 세 대의 오류율과 지연이 안정적일 때 서버 작업을 시작합니다. ALB를 거치지 않는 직접 호출이나 백그라운드 작업이 있다면 별도로 종료를 확인합니다.

## 복귀 확인

패치 후 서버에서 앱을 시작하고 8080 포트의 `/ready`가 HTTP 200을 반환하는지 확인합니다. 그다음 `terraform.tfvars`를 `maintenance_server = null`로 되돌립니다. 이번에는 등록을 **생성**하는 계획을 새로 만듭니다.

```sh
terraform plan -out=restore.tfplan &&
  terraform show -json restore.tfplan | python3 review.py restore api-a1
```

`terraform show restore.tfplan`에서 같은 그룹에 원래 ID와 포트로 한 건만 추가되는지 검토합니다. 검사가 통과하고 복귀 승인을 받은 뒤 적용합니다.

```sh
terraform apply restore.tfplan
check_api_targets
```

네 대가 모두 `healthy`로 돌아온 뒤 내부 클라이언트에서 평소 쓰는 읽기 API를 호출합니다. 한 번 성공한 요청은 다른 세 대 중 하나가 처리했을 수도 있습니다. `api-a1`의 접근 로그나 타깃별 지표에서 실제 요청이 도착하고 정상 응답이 나가는 것까지 확인합니다.

복귀한 서버만 비정상이라면 다음 서버 점검은 보류합니다. [상태 사유](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/check-target-health.html)가 응답 코드 불일치라면 `/ready`의 반환값부터, 시간 초과라면 앱의 수신 포트와 ALB에서 서버까지의 접근 경로부터 확인합니다. 실제 요청에서 오류가 늘면 남은 서버의 여력을 확인하고 해당 타깃을 다시 제외할지 결정합니다.
