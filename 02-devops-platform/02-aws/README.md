[← DevOps & Platform](../README.md) · [운영 방법론](../METHODS.md) · [실습실](../../labs/README.md) · [Lab](../../README.md)

# AWS VPC와 송신 경로

같은 서버에서 사내 API와 S3는 잘 열리는데 외부 결제사에 연결할 때만 가끔 시간이 초과된다. 이럴 때 인터넷 연결 전체를 의심하면 정상인 경로까지 건드리기 쉽다. 먼저 실패한 요청의 출발 서브넷과 목적지 IP를 한 쌍으로 적는다. 두 값이 있어야 어떤 라우팅 테이블의 어느 행을 읽을지 정할 수 있다.

이 글의 범위는 AWS VPC의 IPv4, 가용 영역별 퍼블릭 NAT 게이트웨이와 같은 리전의 S3 게이트웨이 엔드포인트다. 리전 단위 NAT와 IPv6 전용 경로는 제외한다.

장애 중에는 [실제 연결된 테이블](#실제로-적용된-라우팅-테이블-찾기), [포트와 유휴 시간](#연결이-몰릴-때와-조용할-때), [흐름 로그](#흐름-로그로-어디까지-확인할-수-있을까), [S3 전환](#저장소-경로를-옮긴-뒤-발생한-두-가지-실패) 중 증상에 맞는 곳부터 읽어도 좋다. 아래 주소와 부하, 기록은 설명을 위한 가정이다.

## 목적지에 따라 갈리는 출구

프라이빗 서브넷 A에 연결된 라우팅 테이블을 아래처럼 가정하자. 실제로는 서브넷과 명시적으로 연결한 테이블이 없으면 VPC의 기본 테이블을 확인한다.

| 목적지 | 대상 | 용도 |
| --- | --- | --- |
| `10.0.0.0/16` | local | VPC 내부 연결 |
| 리전의 S3 관리형 접두사 목록 | S3 게이트웨이 엔드포인트 | 해당 S3 주소에 접근 |
| `0.0.0.0/0` | NAT-A | 나머지 IPv4 송신 |

[최장 접두사 일치 규칙](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)에 따라 더 구체적인 경로가 우선한다. [S3 엔드포인트](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-endpoints-s3.html)를 이용하는 요청은 기본 경로의 NAT를 지나지 않는다. 따라서 S3 접근 성공으로 NAT의 정상 여부를 판단하기 어렵다. 외부 API를 향하는 요청은 NAT가 있는 퍼블릭 서브넷의 기본 경로가 인터넷 게이트웨이를 향하는지도 확인한다.

두 영역이 NAT-A 하나를 공유하면 관리할 게이트웨이가 줄어든다. 대신 A가 중단될 때 B의 외부 연결까지 영향을 받는다. [영역별 NAT 구성](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)을 택하면 각 서브넷의 기본 경로를 같은 영역의 NAT에 맞추고, 외부 업체가 허용한 송신 IP 목록에도 각 출구를 반영해야 한다.

## 패킷이 나가고 응답이 돌아오기까지

애플리케이션이 이름을 조회해 받은 IPv4 주소가 `203.0.113.20`이고 프록시를 사용하지 않는다고 하자. 연결 풀에서 이미 열린 소켓을 꺼낸 경우에는 최초 연결 당시의 주소가 남아 있을 수 있다. 장애가 끝난 뒤 조회한 DNS 결과와 당시 연결의 실제 목적지를 구분해 둔다. 프록시를 쓴다면 애플리케이션의 첫 홉은 프록시이고, 외부 API까지 가는 두 번째 연결의 출발지는 프록시다.

```text
인스턴스 A 10.0.1.7:49160   ── 사설 서브넷 경로 ──→  NAT-A 사설 주소:변환 포트
                                                       │
                                       공용 서브넷 경로와 인터넷 게이트웨이
                                                       ↓
외부 API 203.0.113.20:443  ←──────────────  NAT-A의 Elastic IP:변환 포트
```

[주소가 바뀌는 두 지점](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)을 기억해 두자. NAT는 원본 사설 주소와 포트를 변환하고 이 연결에 대한 대응 관계를 유지한다. 인터넷 게이트웨이가 퍼블릭 NAT의 사설 주소를 Elastic IP로 매핑한다. 따라서 외부 업체의 허용 목록에는 인스턴스 주소가 아니라 이 경로에서 관찰되는 공인 주소가 필요하다. 응답은 반대 방향으로 매핑을 따라간다. 새 NAT로 경로를 바꿀 때 기존 연결 상태까지 옮겨지는 것으로 가정하면 안 된다.

반환 경로에는 두 종류의 필터가 있다. 인스턴스의 [보안 그룹](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)은 허용한 송신의 응답을 추적한다. NAT 게이트웨이 자체에는 보안 그룹을 붙이지 않는다. [네트워크 ACL](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)은 각 방향을 따로 평가한다. TCP 443으로 나가는 연결에서 응답의 목적지 포트는 처음 보낸 쪽의 임시 포트다. 위 예에서는 사설 서브넷으로 돌아올 때 49160번이고 NAT가 있는 서브넷 바깥에서는 변환된 포트일 수 있다. NAT의 [사용 포트 범위](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)와 각 운영체제의 임시 포트 범위를 구분하고 해당 경계에서 보이는 주소와 포트를 기준으로 규칙 순서를 검토한다.

## 실제로 적용된 라우팅 테이블 찾기

배포로 새 서브넷을 만들었는데 이름이 비슷한 다른 테이블만 고치는 실수가 생기기 쉽다. [서브넷과 라우팅 테이블 연결 규칙](https://docs.aws.amazon.com/vpc/latest/userguide/RouteTables.html)을 적용하려면 명시적 연결과 VPC의 기본 테이블을 한꺼번에 보자. 다음은 이미 조회 권한이 있는 환경에서 AWS CLI v2로 읽는 예다. 리전과 VPC ID 변수에는 대상 계정에서 확인한 값을 쓰며, 이 문서에서 계정에 접속하거나 명령을 실행하지 않았다.

```bash
aws ec2 describe-route-tables \
  --region "$AWS_REGION" \
  --filters "Name=vpc-id,Values=$VPC_ID" \
  --query 'RouteTables[].{Id:RouteTableId,Links:Associations[].{Main:Main,Subnet:SubnetId},Routes:Routes[].{IPv4:DestinationCidrBlock,Prefix:DestinationPrefixListId,Nat:NatGatewayId,Gateway:GatewayId,State:State}}' \
  --output json --no-cli-pager
```

[명령의 반환 구조](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html)와 [JSON 출력 형식](https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-output-format.html)에 맞춰 위 쿼리가 선택한 필드만 그린 가상 예다. ID는 설명용 기호이며 배열에는 한 테이블의 경로 두 개만 남겼다.

```json
[
  {
    "Id": "rtb-app-a",
    "Links": [{"Main": false, "Subnet": "subnet-app-a"}],
    "Routes": [
      {"IPv4": "10.0.0.0/16", "Prefix": null, "Nat": null, "Gateway": "local", "State": "active"},
      {"IPv4": "0.0.0.0/0", "Prefix": null, "Nat": "nat-a", "Gateway": null, "State": "active"}
    ]
  }
]
```

1. 대상 인스턴스의 실제 송신 인터페이스에서 서브넷 ID를 찾는다. 전체 결과의 `Links`에 그 ID가 있으면 해당 테이블을, 없으면 같은 VPC의 `Main: true`인 연결을 찾는다. 기본 테이블을 암묵적으로 쓰는 서브넷의 ID는 결과에 나열되지 않는다. 조회 자체가 실패했거나 결과가 비었으면 계정과 리전, 필터부터 다시 확인한다.
2. 목적지와 일치하는 가장 구체적인 행을 찾는다. S3용 경로는 `IPv4` 대신 `Prefix`에 목록 ID가 담긴다. 선택한 행의 `State`가 `blackhole`이면 그 대상의 사용 가능 여부를 확인한다. 덜 구체적인 기본 경로가 대신 처리한다고 기대하지 않는다.
3. 선택된 NAT의 실제 서브넷에도 같은 절차를 적용한다. 인터넷 목적지라면 해당 테이블의 경로가 이 VPC에 붙은 인터넷 게이트웨이를 가리켜야 한다. `active`는 애플리케이션 응답이나 외부 업체의 허용 여부까지 보장하지 않는다.

`--query`를 빼면 최상위는 `RouteTables`가 담긴 객체다. 위 투영에서는 선택한 필드가 없으면 `null`이 보인다. Transit Gateway, 네트워크 인터페이스, IPv6 등 다른 유형의 경로는 여기서 대상 필드를 생략했으므로 원본 응답을 확인한다. IPv6를 우선 선택한 클라이언트라면 IPv4 경로가 정상이라는 사실로 그 요청을 설명할 수 없다.

## 간헐적 실패를 구분하는 기록

외부 API의 연결 실패 시각과 [NAT 지표](https://docs.aws.amazon.com/vpc/latest/userguide/metrics-dimensions-nat-gateway.html) `ErrorPortAllocation`의 합계를 게이트웨이별로 대조한다. 함께 증가했다면 새 연결에 쓸 출발지 포트를 할당하지 못한 시점이다. 이 지표만으로 상대 서버를 특정할 수는 없다. 애플리케이션의 목적지별 새 연결 수, 연결 풀 재사용률과 배포 시점을 맞춰 본다.

변경 직후부터 새 연결이 급증했다면 직전 풀 설정을 복원한 뒤 연결 성공률과 포트 할당 실패를 함께 관찰한다. 반대로 특정 서브넷의 모든 외부 연결이 끊겼다면 정상 서브넷과 경로 대상부터 비교한다. 같은 시간 초과라도 두 경우의 복구 순서는 다르다.

## 연결이 몰릴 때와 조용할 때

### 피크에 한 업체만 느려진다

한 NAT 뒤의 워커가 같은 목적지 IP, 포트, 프로토콜 조합으로 초당 1,500개의 새 연결을 열고, 하나가 평균 40초 동안 매핑을 점유한다고 가정하자. 정상 상태의 예상 동시 점유는 `1,500 × 40 = 60,000`개다. AWS가 설명하는 영역별 NAT의 [IPv4 주소 하나당 고유 목적지별 동시 연결 한도](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)는 최대 55,000개다. 이 조건이라면 주소 하나로 수요를 감당하기 어렵다. 요청 1,500건이 같은 수의 연결을 뜻하지는 않는다. 연결 풀과 HTTP/2 다중화가 있으면 새 연결률부터 달라진다.

이때 `ActiveConnectionCount`의 최댓값에는 여러 목적지가 섞인다. 전체 수를 한도와 곧바로 비교할 수 없다. DNS에 여러 주소가 있어도 연결이 골고루 퍼진다는 보장은 없다. 워커별 목적지와 풀 크기, 열린 연결 수를 묶고 새 버전의 최대 복제본 수까지 곱해 최악의 집중도를 계산한다. `ConnectionAttemptCount`와 `ConnectionEstablishedCount`에는 SYN 재전송의 집계 차이가 있어 두 값의 차이를 실패 요청 수로 보고하면 안 된다.

우선 재시도에 상한과 지연을 두고 급한 작업과 배치를 나눠 동시성을 줄인다. 연결 재사용을 회복해도 목표 처리량에서 부족하다면 추가 주소와 출구 분산을 비교한다. 주소를 늘릴 때는 계정 할당량과 상대방 허용 목록을 함께 검토한다. 새 연결 오류가 줄었어도 워커 대기열이 계속 늘면 병목을 앞단으로 옮긴 것이다. 성공한 업무 처리량과 가장 오래 기다린 작업의 시간까지 확인한다.

### 한동안 사용하지 않은 뒤 첫 요청만 끊긴다

가령 7분 간격으로 외부 API를 호출하는 작업이 첫 요청에서 연결 재설정을 받고 새 연결에서는 바로 성공한다. [AWS의 TCP 유휴 동작](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-troubleshooting.html)에 따르면 350초 이상 유휴 상태인 연결이 만료된 뒤 내부에서 사용을 재개하면 NAT가 RST로 응답할 수 있다. `IdleTimeoutCount` 증가는 유휴로 전환된 연결 수다. 다시 사용하지 않을 소켓도 포함되므로 사용자 오류 수와 같지 않다.

프록시와 상대 서비스도 독자적인 유휴 제한을 갖는다. 연결을 마지막으로 사용한 시각, 재사용 여부, RST를 받은 시각을 맞춰 보고 일부 워커의 유휴 소켓 폐기 시간을 가장 짧은 경로 제한보다 짧게 잡는 방안을 비교한다. 지나치게 짧으면 TLS 연결 비용과 새 포트 수요가 늘어난다. 다음 유휴 주기까지 관찰하고, 처리 여부가 불명확한 쓰기 요청은 거래 식별자로 결과를 대조한 뒤 재시도한다.

## 흐름 로그로 어디까지 확인할 수 있을까

한 영역의 요청만 실패한다면 같은 배포 버전과 목적지를 쓰는 정상 영역을 비교군으로 둔다. 다음은 [VPC Flow Logs 기본 버전 2 형식](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-records-examples.html)을 본뜬 가상 레코드다. 계정과 인터페이스 식별자는 대체했다. 사용자 정의 형식이나 다른 수집 지점에서는 필드와 주소가 달라진다.

```text
2 000000000000 eni-example 10.0.1.7 203.0.113.20 49160 443 6 3 180 1700000000 1700000060 ACCEPT OK
```

[필드 정의](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html)에 따라 앞의 세 항목은 버전·계정·인터페이스다. 그 다음은 출발지와 목적지, 두 포트, 프로토콜 번호, 패킷 수와 바이트 수, 시작과 끝의 유닉스 시각, 처리 결과와 로그 상태다. 이 행은 해당 인터페이스에서 나가는 TCP 트래픽을 허용했다는 뜻이다. 패킷 세 개가 세 요청을 뜻하지 않으며 TLS 협상 성공도 알 수 없다.

| 관측 조합 | 다음에 확인할 지점 | 결론을 바꾸는 증거 |
| --- | --- | --- |
| 앱 인터페이스에서 송신 `REJECT` | 보안 그룹 송신, 서브넷 ACL 우선순위, 연결이 이미 닫혔는지 | 다른 인터페이스를 기록했거나 종료 뒤의 지연 패킷만 거절됐다면 최초 실패 기록을 다시 찾는다. |
| 송신 `ACCEPT`, 대응하는 응답 미관측 | NAT 경로와 주소 변환, 반환 ACL, 업체가 본 출발지 IP | `SKIPDATA`가 있거나 한 방향만 기록했다면 응답이 없었다고 단정할 수 없다. |
| 양방향 트래픽과 실제 HTTP 403 | 응답 주체, 프록시와 업체의 주소 정책, 애플리케이션 인증 | 중간 프록시가 거절했다면 외부 업체까지 도달하지 않았을 수 있다. |

흐름 로그는 집계 기록이다. 패킷별 순서를 복원하려 들기보다 같은 시간대의 요청 ID와 연결 로그를 묶는다. [Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)는 지원하는 AWS 구간의 구성상 경로를 분석하는 데 유용하다. 해당 구간이 연결 가능해도 인터넷 반대편 서비스의 상태는 별도 증거가 필요하다.

## 저장소 경로를 옮긴 뒤 발생한 두 가지 실패

컨테이너 시작에 필요한 객체를 S3에서 읽는다고 하자. NAT 처리 비용을 줄이려고 게이트웨이 엔드포인트를 연결했더니 실행 중인 다운로드가 끊기고 일부 워커의 새 요청은 `AccessDenied`로 끝났다. 두 증상은 복구 방법이 다르다.

- **전환 순간에만 끊김** — [S3 엔드포인트 경로 전환](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-endpoints-s3.html)은 이미 열린 TCP 연결을 끊을 수 있다. 진행 중인 대용량 전송을 분리하고 재개한 객체의 버전과 체크섬을 확인한다. 새 다운로드가 정상이고 기존 연결에서만 실패했다면 전환 시간을 조사한다.
- **새 요청도 거부됨** — 같은 역할과 버킷, 키를 기준으로 엔드포인트 정책·버킷 정책·호출자 권한을 비교한다. 기존 공인 출발지 기반 조건과 엔드포인트 경유 요청의 조건이 다르다. `aws:SourceIp`를 그대로 적용할 수 없는 경우 `aws:VpcSourceIp`와 VPC 또는 엔드포인트 식별 조건의 의도를 검토한다. 정책 전체를 풀지 말고 의도한 역할의 허용과 비대상 접근 차단을 모두 확인한다.

기능이 복구된 뒤에도 일부 영역에서만 NAT 비용이 남는다면 워커 서브넷의 실제 테이블이 연결 대상에서 빠졌는지, 다른 리전의 버킷이나 별도 프록시를 호출하는지 확인한다. 같은 S3 이름이 보여도 실제 목적지 주소가 해당 접두사 목록에 포함되는지 확인해야 한다.

## 어느 출구를 유지할지 결정하기

[비용 항목](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html)을 게이트웨이 가동 시간, 처리 데이터량, 영역 간 전송으로 분리한다. 영역별 NAT를 하나 더 두면서 줄어드는 영역 간 전송 비용과 늘어나는 고정 비용을 같은 기간에서 비교한다. S3 트래픽을 먼저 엔드포인트로 옮기면 NAT 처리량과 영역 간 전송량이 함께 달라질 수 있다. 공용 출구 중단으로 여러 영역이 함께 영향을 받는 구조라면 [장애 격리 목표](../01-cloud-architecture/README.md)도 함께 검토한다. [리전 단위 NAT](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)는 영역 확장과 라우팅 모델이 달라 이 글의 퍼블릭 서브넷 점검표를 그대로 쓸 수 없다.

실제 변경안에는 서브넷별 기존·신규 경로, 상대방이 허용한 주소, 전환 중 끊길 수 있는 연결, 복원할 테이블 연결과 정책을 함께 적는다. 전용 검증 서브넷에서 먼저 정상 요청과 실패해야 하는 요청을 확인한다. 테이블 하나를 여러 서브넷이 공유하면 행 하나를 바꿔도 전부 영향을 받는다. 변경 전 [Terraform 계획](../03-infrastructure-as-code/README.md)에서 연관 대상을 확인하고, 복원 후에는 기존 연결과 새 연결을 분리해 성공률·대기열·허용 주소가 원래 조건으로 돌아왔는지 확인한다.

[다음 · Terraform 상태와 변경 설계](../03-infrastructure-as-code/README.md)
