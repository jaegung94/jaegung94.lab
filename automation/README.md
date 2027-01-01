[← jaegung94.lab](../README.md)

# Automation

자동화의 범위를 정할 때는 실행 대상, 변경 소유자, 중단 조건부터 적습니다. 서비스 한 대의 등록 해제와 여러 계정의 공통 정책 변경은 같은 도구를 사용해도 검토할 범위가 다릅니다.

| 작업 | 시작 문서 | 확인할 결과 |
| --- | --- | --- |
| 서비스 구성과 변경 계획 | [Terraform 내부 API](terraform/README.md) | 유지할 리소스와 바뀌는 연결 |
| AWS 기반 구축과 팀별 권한 분리 | [플랫폼 구성](platform/README.md) | 계정·상태·실행 권한의 소유자 |
| 대상 발견, 자산 수집, 순차 패치 | [Ansible](ansible/README.md) | 원장 대비 누락, 배치별 성공과 서비스 복귀 |
| 변경 이력과 사고 기록 | [공통 운영 양식](shared/README.md) | 승인 범위, 중단 조건, 복구 증거 |

## 서비스 한 대를 점검할 때

[공통 모듈](terraform/modules/README.md)이 선택한 서버와 [서비스 정책](terraform/services/README.md)이 허용하는 경로를 확인합니다. [환경과 상태](terraform/envs/README.md)를 대조한 뒤 [배포 계획](terraform/changes.md)에서 대상 한 건만 바뀌는지 봅니다. [등록 해제와 복귀](terraform/operations.md) 사이에 [OS 패치](ansible/fleet/maintenance.md)를 수행하는 흐름입니다. 두 실습이 같은 계정이나 인벤토리를 공유한다고 가정하지 마세요.

[내부 API의 버전 제약](terraform/envs/dev/internal-api/versions.tf)은 Terraform 1.11 이상 2.0 미만, AWS 공급자 `~> 5.100`입니다. 이 범위는 다른 플랫폼 예제에 일괄 적용되지 않습니다. 실제 적용 및 원격 플레이북은 인프라와 서비스 상태를 바꿀 수 있습니다.
