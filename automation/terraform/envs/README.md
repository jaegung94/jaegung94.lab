[← Automation](../../README.md) · [Terraform](../README.md)

# 운영 환경 구성

**서비스와 환경을 기준으로 Terraform 실행 폴더를 나눕니다.** 결제와 정산은 같은 운영 계정과 VPC를 쓰지만, 각 서비스의 변경 계획과 상태 파일은 따로 관리합니다.

## 계정과 네트워크

[계정 목록](../../terraform-test-1/catalog/accounts.json)을 바탕으로 [결제 팀의 저장소](../../terraform-test-1/service-template/README.md)를 생성하면 `services/` 아래에 서비스별로 실행 폴더가 세 개씩 생깁니다.

| 환경 | AWS 계정 이름 | 결제 | 정산 |
| --- | --- | --- | --- |
| 개발 | `payments-dev` | `01_PAYMENTS/dev` | `03_SETTLEMENT/dev` |
| 검증 | `payments-stg` | `01_PAYMENTS/stg` | `03_SETTLEMENT/stg` |
| 운영 | `payments-prod` | `01_PAYMENTS/prod` | `03_SETTLEMENT/prod` |

각 환경에서 결제가 VPC와 서브넷을 먼저 만듭니다. 정산은 [같은 환경의 네트워크를 조회](../../terraform-test-1/stacks/workload/shared-infrastructure.tf)해서 사용합니다. 공유 네트워크를 바꾸면 두 서비스 모두 영향을 받습니다.

<details>
<summary>운영 환경에서 변경할 파일</summary>

예를 들어 정산 서비스의 운영 설정은 `services/03_SETTLEMENT/prod/`에서 관리합니다.

| 파일 | 용도 |
| --- | --- |
| `account.json` | 계정, 리전, 네트워크 소유자 확인. 배정 변경은 [계정 목록](../../terraform-test-1/catalog/accounts.json)에서 검토 |
| `workload.json` | [서버 사양과 서비스별 옵션](../../terraform-test-1/stacks/workload/README.md) 변경 |
| `main.tf` | [공통 모듈 버전](../../terraform-test-1/service-template/root.tf.tmpl) 지정과 S3 상태 경로 확인 |

</details>

## 상태와 권한

| 구분 | 운영 기준 |
| --- | --- |
| 배포 대상 | [환경 설정](../../terraform-test-1/service-template/root.tf.tmpl)의 `allowed_account_ids`로 AWS 공급자가 사용할 계정을 제한합니다. |
| 상태 분리 | 계정·리전별 S3 버킷에서 서비스와 환경마다 다른 키를 사용합니다. |
| 동시 작업 | [S3 백엔드](https://developer.hashicorp.com/terraform/language/backend/s3)에 `use_lockfile = true`를 설정하고 버킷 버전 관리를 켭니다. |
| 실행 권한 | [실행 역할](../../terraform-test-1/platform/state/README.md)마다 담당 서비스의 상태 파일과 잠금 파일에 필요한 권한만 부여합니다. |

운영 계정의 S3 버킷에는 다음 두 키를 사용합니다.

```text
services/01_PAYMENTS/prod/terraform.tfstate
services/03_SETTLEMENT/prod/terraform.tfstate
```

<details>
<summary>AWS에 접속하지 않고 결제와 정산의 운영 설정 비교</summary>

저장소 최상단에서 [계정 매핑 도구](../../terraform-test-1/scripts/new-service.py)로 두 서비스를 조회합니다.

```sh
python3 -B automation/terraform-test-1/scripts/new-service.py account-map 01_PAYMENTS prod
python3 -B automation/terraform-test-1/scripts/new-service.py account-map 03_SETTLEMENT prod
```

두 결과 모두 `target`은 `payments-prod`, `network_owner`는 `01_PAYMENTS`입니다. `service_code`는 각각 `payments`와 `settlement`입니다.

</details>

## 내부 API 예제

이 폴더의 [내부 API](dev/internal-api/README.md)는 개발 환경 전용입니다. [계정과 태그](dev/internal-api/main.tf), [S3 키](dev/internal-api/versions.tf)가 개발용으로 지정돼 있습니다. 새 환경을 추가할 때는 서비스 모듈을 재사용하고 해당 환경의 계정, 실행 역할, 서버 목록과 상태 경로를 별도로 지정합니다.

[팀별 저장소 구성](../../terraform-test-1/README.md#결제-승인과-정산을-따라가기) · [변경 관리와 배포](../changes.md)
