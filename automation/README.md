[← jaegung94.lab](../README.md)

# <img src="../.github/images/automation.svg" width="44" alt="">Automation

[Terraform 기초](terraform-practice/README.md) · [저장소 구성 사례](terraform-test-1/README.md) · [Ansible 인벤토리](ansible-practice/README.md) · [운영 문서 양식](shared/README.md)

## Terraform 모듈 설계

**[공통 모듈 설계](terraform/README.md#공통-모듈)**<br>
보안 그룹 연결, 점검 대상 제외, 타깃 등록을 독립적으로 재사용합니다.

**[서비스별 모듈 설계](terraform/README.md#서비스별-모듈)**<br>
내부 API를 예로 들어 포트, 상태 검사, 라우팅 규칙을 한곳에서 정합니다.

## 서버 작업 자동화

| 작업 | 자동화 범위 |
| --- | --- |
| [EC2 보안 그룹 적용](terraform/operations.md#보안-그룹-적용) | 기존 SG를 유지하고 서비스 전용 SG 추가 |
| [ALB 타깃 등록 해제와 재등록](terraform/operations.md#타깃-등록-해제와-재등록) | 점검할 서버 한 대만 트래픽에서 제외하고 복귀 |
| [Ansible 자산 수집](ansible-test-1/README.md#로컬-수집-실습) | 서버별 OS와 커널 버전 수집 |
| [OS와 커널 패치](ansible-test-1/maintenance.md#os와-커널-패치) | 서버 한 대씩 패치하고 서비스 오류 시 중단 |
