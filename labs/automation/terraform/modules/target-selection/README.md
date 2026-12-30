# 타깃 선택

[서버 이름과 ID, AZ](variables.tf)에서 점검 대상 하나를 제외하고 [등록할 인스턴스](outputs.tf)를 반환합니다. 두 AZ 이상에 서버가 남아야 합니다. 실제 서버의 부하와 건강 상태는 별도로 확인합니다.

이 폴더에서 `terraform test`로 [선택 규칙](tests/selection.tftest.hcl)을 확인합니다. AWS 공급자와 계정은 필요하지 않습니다.
