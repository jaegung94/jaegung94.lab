# HTTP 타깃 그룹

[입력](variables.tf)의 VPC와 HTTP 포트로 인스턴스 타깃 그룹을 구성합니다. 등록은 서버 이름별로 관리하며 [출력](outputs.tf)은 그룹 ARN과 등록 목록입니다.

상태 검사 성공 코드는 200, 등록 해제 지연은 300초입니다. [호출 예시](../../services/internal-api/main.tf) · [점검 절차](../../operations.md#타깃-등록-해제와-재등록)
