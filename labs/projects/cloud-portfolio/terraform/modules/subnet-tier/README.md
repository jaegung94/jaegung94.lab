# 계층별 서브넷

[아키텍처 설계](../../../README.md) · [아키텍처 구축](../../../BUILD.md)

한 계층의 AZ별 서브넷과 전용 라우팅 테이블 하나를 만들고 각 서브넷을 연결합니다. 공인 IP 자동 할당을 끕니다. 인터넷 경로를 추가할 계층은 [호출부](../../environments/dev/subnets.tf)에서 결정합니다.

| [입력](variables.tf) | 값 |
| --- | --- |
| `name` | 이름 접두사. 예를 들어 `commerce-dev-app` |
| `vpc_id` | 서브넷과 라우팅 테이블의 VPC ID |
| `cidrs` | AZ 이름과 서로 겹치지 않는 IPv4 대역의 쌍. 최소 두 곳 |

[출력](outputs.tf) `subnet_ids`는 AZ별 서브넷 ID, `route_table_id`는 전용 라우팅 테이블 ID입니다.
