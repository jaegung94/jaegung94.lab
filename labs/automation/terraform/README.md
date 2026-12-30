[← Automation](../README.md)

# Terraform 모듈 설계

**서버를 점검할 때는 트래픽만 끊고 보안 그룹은 유지합니다.** 이 조건을 지키기 위해 서버 전체 목록과 요청을 받을 서버 목록을 따로 관리합니다.

```text
envs/dev/internal-api       개발 계정과 상태 관리
└── services/internal-api   내부 API의 접속 정책
    ├── server-access       모든 서버에 SG 연결
    ├── target-selection    점검 대상 제외
    └── http-targets        남은 서버를 타깃 그룹에 등록
```

## 공통 모듈

| 모듈 | 받는 값 | 책임과 반환값 |
| --- | --- | --- |
| [server-access](modules/server-access/main.tf) | VPC, 출발지 SG, 포트, 서버별 ENI | 전용 SG를 만들고 연결한 뒤 SG ID와 ENI 목록 반환 |
| [target-selection](modules/target-selection/main.tf) | 서버별 ID와 AZ, 점검할 서버 이름 | 남은 AZ 수를 검사하고 등록 대상 목록 반환 |
| [http-targets](modules/http-targets/main.tf) | VPC, 포트, 상태 검사 경로, 등록 대상 | 타깃 그룹과 등록 관계를 관리하고 ARN과 등록 목록 반환 |

공통 모듈은 계정이나 서비스 이름을 고정하지 않습니다. 각 폴더에서 `variables.tf`가 입력과 제약을, `main.tf`가 동작을, `outputs.tf`가 공개할 값을, `versions.tf`가 버전 조건을 정의합니다.

## 서비스별 모듈

[내부 API](services/internal-api/main.tf)는 기존 내부 ALB의 HTTPS 리스너에 호스트 규칙을 추가합니다. 대상 포트는 `8080`, 상태 검사 경로는 `/ready`입니다. 같은 포트 값을 SG와 타깃 그룹에 전달합니다.

| 입력 변경 | SG 연결 | 타깃 등록 |
| --- | --- | --- |
| 평상시 | 4대 | 4대 |
| `maintenance_server = "api-a1"` | 4대 유지 | 3대 |
| `maintenance_server = null` | 4대 유지 | 4대로 복귀 |

서버는 `api-a1`처럼 고정된 이름을 `for_each` 키로 씁니다. 서버 순서가 바뀌어도 등록 주소가 그대로 유지됩니다. 이 실습에서는 점검 후 최소 두 AZ에 서버가 남아야 합니다.

**새 서비스를 추가할 때** 같은 접속 정책이면 환경별 실행 폴더를 추가해 재사용합니다. 포트와 경로만 다르면 서비스 모듈의 입력으로 분리합니다. 로드 밸런서가 필요 없는 배치 작업은 별도 서비스 모듈에서 필요한 기능만 조합합니다.

## 환경별 실행 폴더

[개발 환경](envs/dev/internal-api/main.tf)에서 계정, 리전, 태그와 기존 ALB·EC2 조회를 담당합니다. [상태 경로](envs/dev/internal-api/versions.tf)는 환경·리전·서비스별로 분리합니다. 운영 환경 추가 시 별도 계정과 권한, S3 상태 경로를 사용합니다.

[서버 작업 실습](operations.md) · [AWS 모듈 구조 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html) · [HashiCorp 모듈 조합](https://developer.hashicorp.com/terraform/language/modules/develop/composition)
