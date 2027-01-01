[← DevOps & Platform](../README.md) · [Lab](../../README.md)

# AWS VPC와 송신 경로

같은 서버에서 사내 API와 S3는 잘 열리는데 외부 결제사에 연결할 때만 가끔 시간이 초과된다. 이럴 때 인터넷 연결 전체를 의심하면 정상인 경로까지 건드리기 쉽다. 먼저 실패한 요청의 출발 서브넷과 목적지 IP를 한 쌍으로 적는다. 두 값이 있어야 어떤 라우팅 테이블의 어느 행을 읽을지 정할 수 있다.

이 글의 범위는 AWS VPC의 IPv4, 가용 영역별 퍼블릭 NAT 게이트웨이와 같은 리전의 S3 게이트웨이 엔드포인트다. 리전 단위 NAT와 IPv6 전용 경로는 제외한다.

## 목적지에 따라 갈리는 출구

프라이빗 서브넷 A에 연결된 라우팅 테이블을 아래처럼 가정하자. 실제로는 서브넷과 명시적으로 연결한 테이블이 없으면 VPC의 기본 테이블을 확인한다.

| 목적지 | 대상 | 용도 |
| --- | --- | --- |
| `10.0.0.0/16` | local | VPC 내부 연결 |
| 리전의 S3 관리형 접두사 목록 | S3 게이트웨이 엔드포인트 | 해당 S3 주소에 접근 |
| `0.0.0.0/0` | NAT-A | 나머지 IPv4 송신 |

[최장 접두사 일치 규칙](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)에 따라 더 구체적인 경로가 우선한다. [S3 엔드포인트](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-endpoints-s3.html)를 이용하는 요청은 기본 경로의 NAT를 지나지 않는다. 따라서 S3 접근 성공으로 NAT의 정상 여부를 판단하기 어렵다. 외부 API를 향하는 요청은 NAT가 있는 퍼블릭 서브넷의 기본 경로가 인터넷 게이트웨이를 향하는지도 확인한다.

두 영역이 NAT-A 하나를 공유하면 관리할 게이트웨이가 줄어든다. 대신 A가 중단될 때 B의 외부 연결까지 영향을 받는다. [영역별 NAT 구성](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)을 택하면 각 서브넷의 기본 경로를 같은 영역의 NAT에 맞추고, 외부 업체가 허용한 송신 IP 목록에도 각 출구를 반영해야 한다.

## 간헐적 실패를 구분하는 기록

외부 API의 연결 실패 시각과 [NAT 지표](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) `ErrorPortAllocation`의 합계를 게이트웨이별로 대조한다. 함께 증가했다면 새 연결에 쓸 출발지 포트를 할당하지 못한 시점이다. 이 지표만으로 상대 서버를 특정할 수는 없다. 애플리케이션의 목적지별 새 연결 수, 연결 풀 재사용률과 배포 시점을 맞춰 본다.

변경 직후부터 새 연결이 급증했다면 직전 풀 설정을 복원한 뒤 연결 성공률과 포트 할당 실패를 함께 관찰한다. 반대로 특정 서브넷의 모든 외부 연결이 끊겼다면 정상 서브넷과 경로 대상부터 비교한다. 같은 시간 초과라도 두 경우의 복구 순서는 다르다.

[다음 · Terraform 상태와 변경 설계](../03-infrastructure-as-code/README.md)
