[← DevOps · SRE · Platform](../README.md) · [운영 방법론](../METHODS.md) · [실습실](../../labs/README.md) · [Lab](../../README.md)

# 클라우드 네트워크 설계와 운영

클라우드 네트워크의 설계 단위는 허용할 통신이다. 출발지와 목적지를 정하고 이름 해석, 경로 선택, 접근 제어를 차례로 구성한다. 운영팀은 각 통신에 대해 정상 응답이 어디서 돌아오고 어느 지점에서 차단을 확인할 수 있는지 설명할 수 있어야 한다.

이 글에서는 AWS VPC를 기준으로 네트워크 설계서를 작성한다. VPC는 리전 안에서 주소와 경로를 직접 관리하는 가상 네트워크다. 애플리케이션 내부의 요청 분배는 [서비스 네트워킹](../09-networking/README.md)에서 다룬다.

## 1. 주소 할당 계획

### 연결 범위와 주소 대장

사내망, 다른 리전과 계정, 컨테이너 네트워크, 연결 예정인 외부 조직의 주소부터 수집한다. [RFC 1918](https://www.rfc-editor.org/rfc/rfc1918.html)에 정의된 사설 IPv4 주소는 서로 다른 조직에서 재사용할 수 있다. 같은 주소를 쓰는 망을 연결하면 목적지만으로 어느 쪽에 보낼지 판단하기 어려워진다.

주소 대장에는 대역과 접두사 길이, 할당받은 계정과 리전, 사용 목적, 반환 조건을 둔다. [VPC IPAM의 주소 풀](https://docs.aws.amazon.com/vpc/latest/ipam/planning-ipam.html)을 이용하면 상위 대역을 용도와 지역별로 나누고 할당 단위를 정할 수 있다. 주소가 겹치는 기존 망은 재할당과 서비스 단위 연결의 비용을 비교한다.

### 서브넷과 증설 여유

서브넷은 한 가용 영역에 속한다. 영역별로 외부 진입, 애플리케이션 실행, 데이터 저장처럼 경로와 필터 정책이 다른 구간을 나눈다. 각 구간의 최대 동시 점유량을 계산할 때는 서버 외에 로드 밸런서, 관리형 서비스의 네트워크 인터페이스와 교체 도중 겹치는 자원도 포함한다.

일반적인 AWS IPv4 서브넷에서는 [예약 주소](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)를 제외하고 가용량을 구한다. 영역별 남은 주소를 배포와 장애 우회에 필요한 추가 주소와 비교한다. 주소가 부족한 구간을 넓히려면 새 서브넷으로 옮겨야 할 자원과 그 자원을 참조하는 설정을 미리 파악한다.

## 2. 인입·내부·송신 경로

경로표는 패킷의 목적지 대역에 따라 다음 전달 대상을 고른다. 먼저 출발 서브넷과 연결된 표를 찾고, 직접 연결된 표가 없으면 VPC의 기본 표를 확인한다. [경로 우선순위](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)에서 더 긴 접두사가 우선한다. 기본 경로만 확인하면 특정 서비스에만 적용되는 경로를 놓치기 쉽다.

| 방향 | 설계할 내용 | 개통 전 대조 대상 |
| --- | --- | --- |
| 인터넷 인입 | 공개 이름, 인터넷 게이트웨이, 외부 로드 밸런서, 내부 대상 | 공개된 주소와 수신 포트, 인증서, 대상의 응답 경로 |
| 내부 통신 | 사설 이름, 로컬·연결망 경로, 허용할 호출 주체 | 실제 해석된 주소, 양쪽 경로표와 접근 규칙 |
| 인터넷 송신 | 외부 업체가 식별할 출발 주소, 출구의 위치와 용량 | 외부에서 관측한 주소, 동시 연결과 전송량, 출구 장애 범위 |
| AWS 서비스 접근 | 서비스별 엔드포인트 종류, 접근 정책, 이름 해석 방식 | 호출 리전, 경유한 접점, 서비스의 요청 승인 기록 |

사설 IPv4 주소를 외부 통신용 주소로 바꾸는 장치가 NAT다. [가용 영역별 NAT 게이트웨이](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)를 쓰면 다른 영역으로 우회하는 경로와 영역 중단의 영향을 직접 검토해야 한다. 출구를 중앙에 모으면 검사와 정책 배포가 쉬워지는 대신 추가 경유 비용과 공통 장애 범위가 생긴다.

IPv6에서는 기본 경로와 필터를 독립적으로 검토한다. 밖으로 시작하는 연결과 그 응답만 허용하려면 [송신 전용 인터넷 게이트웨이](https://docs.aws.amazon.com/vpc/latest/userguide/egress-only-internet-gateway.html)를 선택할 수 있다. 두 주소 체계를 함께 쓰면 각 주소로 도달한 서비스와 적용된 정책을 모두 확인한다.

## 3. 계정 간 연결과 사내망 연동

| 필요한 연결 | 선택지 | 운영상의 제약 |
| --- | --- | --- |
| 두 VPC의 직접 통신 | [피어링](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) | 연결을 이어 붙여 제삼의 VPC로 통과할 수 없다. 망이 늘면 양쪽에서 관리할 경로가 늘어난다. |
| 다수 망의 통신 분리 | [Transit Gateway](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) | 연결별로 어떤 표를 참조하고 어느 표에 경로를 전파할지 정한다. 전파를 잘못 열면 분리한 환경도 이어진다. |
| 지정한 서비스만 공유 | [인터페이스 엔드포인트](https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html) | 소비자 측 서브넷의 주소, 보안 그룹, 사설 DNS와 영역별 비용을 관리한다. |
| 사내망과 연결 | [Site-to-Site VPN](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNTunnels.html), Direct Connect | 양쪽의 경로 선택과 우회 회선의 처리량을 시험한다. [전용 연결의 암호화](https://docs.aws.amazon.com/directconnect/latest/UserGuide/encryption-in-transit.html)는 요구 수준에 맞게 별도로 구성한다. |

사내망 연동은 DNS 질의의 방향도 나눠야 한다. [Route 53 Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)의 인바운드 엔드포인트는 사내에서 VPC로 들어오는 질의를 받는다. 반대 방향은 아웃바운드 엔드포인트와 전달 규칙으로 구성한다. 도메인별 최종 응답 주체를 명시하면 두 망이 서로에게 같은 질의를 돌려보내는 문제를 줄일 수 있다.

## 4. 접근 제어와 변경 검증

[보안 그룹과 네트워크 ACL](https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html)은 검사 위치와 응답 처리 방식이 다르다. 보안 그룹은 연결 상태를 추적하고 네트워크 인터페이스에 적용된다. 서브넷 경계의 ACL은 양방향을 독립적으로 검사하므로 응답 포트와 규칙 순서를 함께 본다. 네트워크가 허용한 요청에도 서비스의 권한 검사가 남는다.

<a id="저장소-경로를-옮긴-뒤-발생한-두-가지-실패" name="저장소-경로를-옮긴-뒤-발생한-두-가지-실패"></a>

### S3 엔드포인트 전환 검사

[S3 게이트웨이 엔드포인트](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html)를 연결할 때는 같은 경로표를 사용하는 서브넷을 모두 찾는다. 전환 중인 연결과 새로 여는 연결은 별도로 관찰한다.

- **전송 중 연결이 닫힌다.** 경로가 바뀌면서 기존 연결이 끊길 수 있다. 진행 중 전송의 재개 가능 여부를 확인하고 새 연결에서 같은 객체를 읽을 수 있는지 검사한다.
- **서비스가 접근을 거부한다.** 요청 ID와 실제 호출 역할을 확보한다. 경유한 엔드포인트와 [버킷 정책의 원본 조건](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-bucket-policies-vpc-endpoint.html)을 맞춰 보고 엔드포인트 정책도 확인한다. 장애 조사에 필요한 관리 경로가 같은 제한에 묶이지 않도록 준비한다.

변경을 되돌릴 때는 이전 경로로 돌아간 요청이 정책도 통과하는지 확인한다. 경로와 정책의 적용 시점이 다르면 전환 순서에 따라 접근이 끊길 수 있다.

## 5. 통신 장애의 증거를 읽는 순서

1. 영향을 받은 위치에서 질의한 이름과 해석된 주소, 프로토콜, 포트, 시각을 기록한다. 결과가 달라지면 DNS 전달과 캐시부터 검사한다.
2. [Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)로 지원되는 구간의 구성상 도달 가능성을 확인한다. 실제 프로그램 응답과 일치하는지는 별도 요청으로 검증한다.
3. [VPC Flow Logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html)에서 일치하는 흐름을 찾는다. 허용 기록만으로 인증서 검증이나 업무 처리가 끝났다고 판정할 수 없다. 대상 서비스의 로그와 같은 시각을 대조한다.
4. 변경 전에 허용과 거부가 예상되는 통신을 각각 지정한다. 적용 후 어느 쪽이든 예상을 벗어나면 대상 확대를 보류하고 변경한 표·규칙·이름을 순서대로 복구한다.

[실습 · 서브넷과 S3 접근 경로](../../labs/terraform/examples/private-egress/README.md) · [실습 · 네트워크 경계와 감사](../../labs/aws-security-architecture.md)

[다음 · Infrastructure as Code 설계와 변경관리](../03-infrastructure-as-code/README.md)
