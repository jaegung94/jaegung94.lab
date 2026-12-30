# 보안 그룹 간 TCP 연결

[아키텍처 설계](../../../README.md) · [아키텍처 구축](../../../BUILD.md)

한쪽이 TCP 연결을 시작할 때 필요한 송신 규칙과 상대편의 수신 규칙을 함께 관리합니다. 두 보안 그룹은 같은 VPC에 두며 기존 규칙을 인라인으로 함께 관리하지 않습니다.

| [입력](variables.tf) | 값 |
| --- | --- |
| `source_sg_id` | 연결을 시작하는 보안 그룹 ID |
| `destination_sg_id` | 연결을 받는 보안 그룹 ID |
| `port` | 대상 TCP 포트 하나 |

[출력](outputs.tf) `connection`으로 두 보안 그룹 ID와 포트를 확인합니다. [호출 예시](../../environments/dev/security.tf)에서 ALB와 앱 사이의 8080 규칙을 볼 수 있습니다.
