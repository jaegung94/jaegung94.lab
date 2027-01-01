[← Automation](../README.md) · [Terraform](README.md)

# 변경 관리와 배포

`maintenance_server = "api-a1"` 한 줄을 바꾼 뒤 계획에 `1 to destroy`가 찍혔습니다. 이 배포를 승인해도 될까요? 점검을 위해 타깃 등록 한 건을 해제하는 거라면 예상한 결과입니다. 보안 그룹 연결 한 건이 사라지는 거라면 작업을 멈춰야 합니다. 그래서 변경을 요청할 때는 **무엇이 바뀌고 무엇이 그대로여야 하는지**를 먼저 적어 둡니다. 계획을 열어 본 뒤에야 기대한 결과를 정하면 뜻밖의 변경도 대수롭지 않게 넘기기 쉽습니다.

## 변경 범위

이번 점검의 검토 요청을 짧게 적으면 이렇습니다.

> 서울 개발 환경의 내부 API에서 `api-a1` 한 대를 점검합니다. 기존 타깃 그룹에서 이 인스턴스의 8080 등록만 해제합니다. 보안 그룹 연결 네 건과 리스너 규칙은 유지합니다. 남은 세 대로 부하를 감당하기 어렵다면 작업을 미룹니다.

변경하는 위치에 따라 이 요청을 확인할 범위가 달라집니다.

| 바꾸는 곳 | 검토할 내용 |
| --- | --- |
| [개발 환경 입력](envs/dev/internal-api/terraform.tfvars.example) | 점검할 이름이 실제 인스턴스 ID와 맞는지 대조합니다. |
| [서비스의 상태 검사 경로](services/internal-api/main.tf) | 이 모듈을 쓰는 모든 환경에서 해당 경로가 200을 반환하는지 봅니다. |
| [공통 타깃 선택 로직](modules/target-selection/main.tf) | 호출하는 서비스를 찾고 각 환경에서 제외되는 서버와 남는 가용 영역을 비교합니다. |

## 다시 같은 계획을 만들려면

이 예제는 로컬 경로로 모듈을 불러옵니다. 그래서 실행 폴더와 공통 모듈을 함께 담은 Git 커밋을 기록합니다. AWS 공급자는 [잠금 파일](envs/dev/internal-api/.terraform.lock.hcl)로 선택한 버전과 체크섬을 추적합니다. [공급자 잠금 파일](https://developer.hashicorp.com/terraform/language/files/dependency-lock)이 로컬 모듈이나 작업자가 입력한 서버 이름까지 저장해 주지는 않습니다.

예를 들어 `terraform.tfvars`에서만 점검 대상을 바꾸면 Git 커밋은 전과 같습니다. 작업 기록에 실행 폴더, 계정, 대상 이름과 ID, 변경 전후 값을 함께 남겨야 다른 사람이 같은 작업을 검토할 수 있습니다. 자격 증명과 상태 파일, 민감한 값이 담길 수 있는 [저장된 계획](https://developer.hashicorp.com/terraform/cli/commands/plan)은 Git에 올리지 않습니다.

## 배포 절차

아래는 [개발 환경](envs/dev/internal-api/README.md)이 이미 구성되어 있고 `api-a1`을 점검 대상으로 지정한 경우입니다. 명령은 해당 폴더에서 실행합니다.

```sh
terraform plan -out=drain.tfplan
terraform show drain.tfplan
terraform show -json drain.tfplan | python3 review.py drain api-a1
```

계획에서 삭제되는 주소는 다음 한 곳이어야 합니다.

```text
module.api.module.targets.aws_lb_target_group_attachment.server["api-a1"]
```

[검토 스크립트](envs/dev/internal-api/review.py)는 변경 건수와 방향, 기존 타깃 그룹, 인스턴스 ID, 포트, 나머지 등록 목록을 대조합니다. 계획 생성이나 검사가 실패하면 여기서 멈춥니다. 검사를 통과해도 작업자가 처음부터 잘못된 서버를 골랐을 수 있습니다. 검토자는 출력된 ID를 점검 요청과 비교하고 [남은 서버 상태와 처리 여력](operations.md#타깃-등록-해제와-재등록)을 확인합니다.

승인 대상은 방금 검토한 계획 파일입니다. [저장한 계획을 적용하면](https://developer.hashicorp.com/terraform/cli/commands/apply) 추가 확인 없이 실행되므로 승인 후에만 다음 명령을 실행합니다.

```sh
terraform apply drain.tfplan
```

승인을 기다리는 사이 다른 배포가 있었거나 입력이 바뀌었다면 계획을 새로 만들고 다시 검토합니다. 적용 후에는 ALB에서 기존 요청이 끝났는지, 남은 서버의 오류율과 응답 시간이 작업 전과 비교해 어떤지 확인합니다.

## 이상이 생겼을 때

**적용 도중 연결이 끊겼다면** 먼저 ALB의 등록 목록을 봅니다. AWS에서 등록 해제가 끝났는데 Terraform이 결과를 기록하지 못했을 수도 있습니다. 실행 중인 작업이 없는지 확인한 뒤 `terraform plan -refresh-only`로 상태와 실제 리소스의 차이를 읽고, 일반 `terraform plan`으로 다음 변경을 확인합니다.

**등록을 해제하자마자 오류가 늘었다면** 서버 점검을 보류합니다. 아직 정상인 `api-a1`을 복귀시킬 수 있다면 입력을 `null`로 돌리고 [재등록 계획](operations.md#복귀-확인)을 검토합니다. 이미 서버를 중지했다면 앱이 정상 응답할 때까지 기다리거나 다른 정상 서버로 용량을 확보해야 합니다.

입력을 되돌려도 이미 처리에 실패한 요청까지 복구되지는 않습니다. 마지막으로 실제 API 호출을 확인하고 영향 시간과 처리 결과를 기록합니다.

이 저장소의 [PR 검사](../../.github/workflows/internal-api.yml)는 코드 형식과 모듈 동작, 검토 스크립트를 검사합니다. 실제 AWS 환경의 계획 승인과 적용은 별도 작업입니다.
