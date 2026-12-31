[← Automation](../README.md) · [Terraform](README.md)

# 변경 관리와 배포

**변경한 파일이 어느 서비스에 영향을 주는지 먼저 확인합니다.** 결제와 정산이 VPC를 공유할 때는 결제 설정 한 줄을 바꿔도 두 서비스의 검증이 필요할 수 있습니다.

## 변경 범위

| 변경 내용 | 검증할 대상 |
| --- | --- |
| 결제 개발 환경의 ECR 사용 설정 | 결제 dev |
| 결제 개발 환경의 공유 VPC 엔드포인트 | 결제 dev와 정산 dev |
| 도메인 공통 검사 스크립트 | 결제와 정산의 dev · stg · prod 전체 |

[변경 대상 선택 코드](../terraform-test-1/service-template/select-roots.py)는 생성된 서비스 저장소 안에서 영향을 받는 실행 폴더를 찾습니다. 다른 저장소에서 같은 네트워크를 쓰는 팀은 별도로 확인합니다.

## 배포 절차

1. **버전 고정** — [공통 모듈 저장소](../terraform-test-1/library-template/PUBLISH.md)에서 검증한 커밋으로 모듈의 `ref`를 고정합니다. 공급자 버전은 [`.terraform.lock.hcl`](https://developer.hashicorp.com/terraform/language/files/dependency-lock)로 관리합니다.
2. **변경 검토** — 해당 환경에서 `terraform plan`을 실행해 생성·수정·삭제·교체 대상을 확인합니다. 예상하지 않은 변경이 있으면 원인을 먼저 찾습니다.
3. **승인과 적용** — [저장한 계획을 적용](https://developer.hashicorp.com/terraform/cli/commands/apply)할 때는 추가 확인을 묻지 않습니다. [담당자](../terraform-test-1/docs/github-standards.md)가 승인한 계획 파일을 해당 환경에 적용합니다.
4. **결과 확인** — 실제 요청의 성공률과 응답 시간을 확인합니다. 개발 → 검증 → 운영 순으로 같은 모듈 커밋을 사용하되 변경 계획은 각 환경에서 새로 만듭니다.

[계획 파일](https://developer.hashicorp.com/terraform/cli/commands/plan)과 상태 파일에는 민감한 값이 포함될 수 있습니다. Git에 올리지 않고 접근 권한과 보관 기간을 제한합니다.

## 이상이 생겼을 때

| 상황 | 대응 |
| --- | --- |
| 콘솔에서 긴급 변경 | `terraform plan -refresh-only`로 실제 변경을 확인합니다. 유지할 설정은 코드에 반영하고 일반 `plan`으로 다시 비교합니다. |
| 적용 도중 실패 | 다음 환경 배포를 멈춥니다. 이미 반영된 리소스와 상태를 확인하고 수정한 코드로 새 계획을 검토합니다. |
| 배포 후 오류 증가 | 트래픽을 정상 경로로 돌리고 [복구 절차](../shared/templates/runbook.md)를 따릅니다. 이전 버전으로 되돌릴 때도 삭제·교체와 데이터 복구 필요 여부를 확인합니다. |

<details>
<summary>저장소에서 검증하는 범위</summary>

[내부 API 검사](../../.github/workflows/internal-api.yml)는 Terraform 형식, 모듈 동작과 변경 계획 검사 코드를 확인합니다. [결제·정산 템플릿](../terraform-test-1/service-template/README.md)은 별도 저장소를 만드는 예시입니다. Lab의 워크플로는 운영 환경에 배포하지 않습니다.

아래 명령은 저장소 최상단에서 AWS 연결 없이 서비스 생성과 변경 범위를 검사합니다.

```sh
python3 -B automation/terraform-test-1/scripts/test-service-factory.py
python3 -B -m unittest discover -s automation/terraform-test-1/service-template/tests
```

</details>

[적용 전 점검표](../terraform-practice/docs/03-operations/pre-apply-checklist.md) · [서버 점검과 복귀](operations.md) · [운영 문서 양식](../shared/README.md) · [장애 보고서](../shared/templates/incident-report.md)
