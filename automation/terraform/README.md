[← Automation](../README.md)

# Terraform

내부 API에 서버 한 대를 추가할 때는 [개발 환경의 서버 목록](envs/dev/internal-api/terraform.tfvars.example)을 바꿉니다. 모든 서버에 적용할 상태 검사 경로를 바꿀 때는 [서비스 모듈](services/internal-api/main.tf)을 수정합니다.

| 구분 | 결정할 내용 | 내부 API 예시 |
| --- | --- | --- |
| [공통 모듈 설계](modules/README.md) | 여러 서비스에서 재사용할 기능 | 보안 그룹 연결, 타깃 선택과 등록 |
| [서비스 모듈 설계](services/README.md) | 한 서비스에 공통으로 적용할 정책 | TCP 8080, `/ready`, 호스트별 라우팅 |
| [운영 환경 구성](envs/README.md) | 배포 대상과 상태 저장 위치 | 계정, 리전, 서버 목록, S3 경로 |

## 내부 API 구성

```text
envs/dev/internal-api       개발 계정에서 기존 ALB와 EC2 조회
└── services/internal-api   서비스 포트와 상태 검사 경로 결정
    ├── server-access       모든 서버에 보안 그룹 연결
    ├── target-selection    점검 대상을 뺀 서버 목록 계산
    └── http-targets        목록에 있는 서버만 타깃 그룹에 등록
```

[변경 관리와 배포](changes.md) · [보안 그룹 적용](operations.md#보안-그룹-적용) · [타깃 등록 해제와 재등록](operations.md#타깃-등록-해제와-재등록)

## 관련 자료

[Terraform 기초](../platform/aws/README.md) · [팀별 저장소 구성](../platform/teams/README.md) · [AWS 모듈 구조 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html)

[타깃 선택](modules/target-selection/README.md) · [접근 제어](modules/server-access/README.md) · [HTTP 등록](modules/http-targets/README.md) · [서비스 조합](services/internal-api/README.md)
