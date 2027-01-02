[Terraform 실습과 명령](../../README.md) · [입력](variables.tf) · [자원](main.tf) · [출력](outputs.tf) · [시험](tests/gateway.tftest.hcl) · [버전](versions.tf)

# aws-private-paths

기존 VPC에 새 서브넷을 만들고 각 서브넷과 라우팅 테이블을 같은 키로 연결한다. 한 S3 게이트웨이 엔드포인트가 이 테이블들에 연결된다. 외부와 공유하는 기존 라우팅 테이블을 수정하는 예제는 다루지 않는다.

| 입력 | 책임 |
| --- | --- |
| `vpc_id`, `region` | 루트가 대상 VPC와 공급자 리전을 맞춘다. 이 모듈은 ID 형식과 AZ 이름의 리전 부분만 검사한다. |
| `subnets` | 논리 키별 `az`와 `cidr_block`. 서로 다른 두 표준 영역 이상과 고유한 사설 /24 대역을 받는다. |
| `reader_role_arn` | `arn:aws:iam` 형식의 명시적인 역할 한 개. 와일드카드를 허용하지 않는다. |
| `artifact_bucket` | 같은 리전의 기존 버킷 이름. 실습에서는 소문자·숫자·하이픈만 받는다. |

코드를 검토할 때 [서브넷](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v5.100.0/website/docs/r/subnet.html.markdown)의 퍼블릭 IP 자동 할당, [테이블](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v5.100.0/website/docs/r/route_table.html.markdown), [명시적 연결](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v5.100.0/website/docs/r/route_table_association.html.markdown), [엔드포인트](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v5.100.0/website/docs/r/vpc_endpoint.html.markdown)의 `route_table_ids`를 순서대로 읽는다. 엔드포인트 연결은 한 곳에서 관리한다. 동일한 연결을 별도 연결 자원으로 중복 선언하지 않는다.

`paths`는 각 키의 서브넷과 테이블 ID를 반환한다. `endpoint_id`는 공통 게이트웨이의 식별자다. `paths`를 사용하는 호출자는 연결 작업과 엔드포인트 생성에 대한 의존성도 받는다. 계획 중 실제 ID는 아직 미정일 수 있다.

## 입력 키와 상태 주소를 대조하기

`blue` 한 개를 골라 [자원 정의](main.tf)에서 `for_each`와 `each.key`를 따라간다. [예제 루트](../../examples/private-egress/main.tf)의 호출 이름은 `paths`다. 설계표에는 다음 관계가 보여야 한다.

- `module.paths.aws_route_table_association.private["blue"]`는 같은 키의 서브넷 ID와 테이블 ID를 참조한다.
- `module.paths.aws_vpc_endpoint.artifacts`는 모든 전용 테이블 ID를 받는다. 키가 늘어도 엔드포인트는 한 개다.
- [모의 시험](tests/gateway.tftest.hcl)은 키 집합과 정책을 검사한다. 연결 객체의 수가 맞아도 ID를 잘못 연결할 수 있다. 코드 검토에서는 양쪽 참조를, 적용 후에는 실제 ID의 대응을 확인한다.

### 정책을 어디까지 믿을 수 있을까

[게이트웨이 정책](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)은 지정한 역할과 `releases/*`의 `s3:GetObject`만 대상으로 삼는다. 이 엔드포인트를 통과하는 목록 조회, 다른 버킷 읽기, ECR 레이어 읽기는 허용하지 않는다. 역할과 버킷의 권한, 암호화 키 사용 권한, 실제 네트워크 조건도 별도로 필요할 수 있다. 기존 사용자가 일반 S3 접근을 기대하는 테이블에 이 정책을 적용하면 그 접근을 끊을 수 있다.

모의 시험은 선언에서 공개 주소 자동 할당을 껐는지, 같은 키로 테이블 연결이 준비됐는지, 서비스 이름과 정책이 맞는지 본다. 실제 경로가 연결됐는지, 동일한 VPC에 이미 있는 대역과 겹치는지, 역할에 접근 권한이 있는지는 확인하지 못한다. [경로 전환 시 주의할 점](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html)과 함께 읽는다.

[다음 · 두 모듈 조합](../../examples/private-egress/README.md)
