# 서버 접근 제어

[입력](variables.tf)으로 받은 VPC에 서비스 전용 보안 그룹을 만들고 지정한 출발지 SG의 TCP 포트 하나를 허용합니다. [서버별 기본 ENI와 SG ID](outputs.tf)를 반환합니다.

다른 관리자가 ENI의 전체 SG 목록을 선언하는 환경에서는 연결 방식이 충돌합니다. [실행 전 확인](../../operations.md#보안-그룹-적용) · [호출 예시](../../services/internal-api/main.tf)
