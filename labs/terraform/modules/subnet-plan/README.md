[Terraform 실습과 명령](../../README.md) · [입력 검증](variables.tf) · [계산](main.tf) · [출력](outputs.tf) · [시험](tests/addresses.tftest.hcl) · [버전](versions.tf)

# subnet-plan

계정에 접속하기 전에 설계안을 검토하는 모듈이다. 키 이름과 주소 배정 번호를 분리해 새 키를 앞에 끼워 넣어도 기존 주소가 밀리지 않게 한다. 실제 IP 할당이나 사용량 조회는 하지 않는다.

| 입력 | 제약과 단위 |
| --- | --- |
| `vpc_cidr` | `10.0.0.0/8` 안에서 네트워크 주소로 적은 /16 한 개 |
| `zones` | 소문자로 시작하는 논리 키의 맵. 최소 두 곳, 표준 AZ 이름과 슬롯 모두 중복 금지 |
| `az`, `slot` | 가용 영역 이름, /24 대역의 세 번째 옥텟이 되는 0~255 정수 |
| `steady_ips`, `surge_ips`, `reserve_ips` | 평소 점유, 교체 중 추가 점유, 정책상 남길 주소 개수. 음수와 분수 금지 |

[`cidrhost`](https://developer.hashicorp.com/terraform/language/functions/cidrhost)로 네트워크 시작 주소를 대조하고 [`cidrsubnet`](https://developer.hashicorp.com/terraform/language/functions/cidrsubnet)에 8비트를 더해 대역을 나눈다. [AWS의 일반 IPv4 서브넷 예약 규칙](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)을 적용해 각 /24에서 251개를 사용 가능하다고 가정한다. BYOIP, IPv6, 서로 다른 크기의 서브넷은 범위에서 제외한다.

| 기본 입력의 키 | `subnets`에 들어가는 영역과 대역 | `headroom` |
| --- | --- | ---: |
| blue | ap-northeast-2a · 10.42.10.0/24 | 251 − 180 − 40 − 20 = 11 |
| green | ap-northeast-2c · 10.42.20.0/24 | 251 − 200 − 31 − 20 = 0 |

`green`의 0은 미리 남겨 둔 20개 외에는 계획상 여유가 없다는 뜻이다. 운영 중인 다른 ENI가 계산에서 빠졌다면 실제 배포는 실패할 수 있다. 이 모듈은 입력 밖에 있는 대역과의 중복이나 영역의 존재 여부를 확인하지 않는다.

## 모듈 설계 결과에 남길 내용

[루트 입력](../../examples/private-egress/variables.tf)의 `network`에서 이 모듈로 넘기는 값은 `cidr` 하나다. VPC ID와 버킷 이름은 계산에 쓰이지 않는다. 한 영역을 추가하려면 기존 항목을 유지하고 `zones`에 새 키를 넣는다. 키를 정렬한 순번으로 슬롯을 정하면 `amber`가 앞에 들어오는 순간 기존 주소가 바뀔 수 있다.

설계표에 `subnets`를 소비하는 다음 모듈과 `headroom`을 보는 사람을 각각 적는다. 계산 결과를 별도 원격 상태에 저장하지 않고 [같은 루트에서 전달](../../examples/private-egress/main.tf)하는 이유도 남긴다.

**확인 문제**는 `amber`를 추가할 때 슬롯을 0과 10으로 각각 선택하는 것이다. 0이면 `10.42.0.0/24`가 추가되고, 10이면 `blue`와 충돌해 `var.zones`에서 거부돼야 한다. 주소 수가 넉넉해도 대역 충돌은 별개다.

[다음 · AWS 경로](../aws-private-paths/README.md)
