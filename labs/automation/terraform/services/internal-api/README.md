# 내부 API

[환경에서 전달한](../../envs/dev/internal-api/main.tf) 서버, 내부 ALB 리스너와 호스트 이름을 사용합니다. [공통 모듈 세 개](main.tf)를 조합해 TCP 8080 접근, HTTP 상태 검사와 타깃 등록을 관리합니다.

[입력](variables.tf) · [출력](outputs.tf) · [모듈 설계](../../README.md)
