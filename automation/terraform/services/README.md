[← Automation](../../README.md) · [Terraform](../README.md)

# 서비스 모듈 설계

[내부 API 모듈](internal-api/main.tf)은 요청을 받을 호스트와 서버를 연결합니다. 개발 환경에서는 기존 내부 로드 밸런서의 HTTPS 리스너로 들어온 요청을 EC2의 `8080` 포트로 전달합니다.

## 공통 모듈 조합

| 정책 | 구현 |
| --- | --- |
| 접근 허용 | 서비스 포트를 `local.port`에 한 번만 정하고 [보안 그룹](../modules/server-access/main.tf)과 타깃 그룹에 같은 값을 전달합니다. |
| 상태 검사 | [타깃 그룹](../modules/http-targets/main.tf)의 상태 검사 경로는 `/ready`, 성공 코드는 HTTP 200입니다. |
| 트래픽 전환 | 보안 그룹은 전체 서버에 연결하고 타깃 그룹에는 `module.selection.targets`에 있는 서버만 등록합니다. |

## 서버 한 대를 점검할 때

| [환경 입력값](../envs/dev/internal-api/terraform.tfvars.example) | 보안 그룹 연결 | 타깃 등록 |
| --- | ---: | ---: |
| `maintenance_server = null` | 4대 | 4대 |
| `maintenance_server = "api-a1"` | 4대 | 3대 |
| 점검 후 다시 `null` | 4대 | 4대 |

`api-a1`처럼 고정된 이름을 `for_each`의 키로 씁니다. 서버 목록의 순서가 바뀌어도 다른 서버의 등록 주소가 유지됩니다.

<details>
<summary>새 서비스에 재사용하는 기준</summary>

- **같은 API를 다른 환경에 배포**할 때는 계정과 서버 정보를 [환경별 실행 폴더](../envs/README.md)에서 전달합니다.
- **포트와 상태 검사 경로만 다른 API**가 생기면 두 값을 서비스 모듈의 입력으로 분리합니다. 현재 예시에서는 `8080`과 `/ready`로 고정돼 있습니다.
- **로드 밸런서가 없는 배치 작업**은 필요한 공통 모듈만 조합해 별도 서비스 모듈을 만듭니다.

</details>

[서비스 입력](internal-api/variables.tf) · [서비스 출력](internal-api/outputs.tf) · [서버 점검과 복귀](../operations.md) · [HashiCorp 모듈 조합](https://developer.hashicorp.com/terraform/language/modules/develop/composition)
