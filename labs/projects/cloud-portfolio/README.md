[jaegung94.lab](../../../README.md)　/　**아키텍처 설계**　·　[아키텍처 구축 →](BUILD.md)

# 아키텍처 설계

**쇼핑몰 주문 API는 외부 요청을 받아야 합니다. 주문 DB에는 앱만 접근할 수 있어야 합니다.**

서울 리전의 개발용 VPC를 진입점, 앱, DB 세 계층으로 나눕니다. 각 계층에 가용 영역(AZ) 두 곳을 배정하고, 진입점에만 인터넷 경로를 연결합니다.

```mermaid
flowchart LR
    client["테스트 PC"] -->|HTTPS 443| alb
    subgraph vpc["개발 VPC · 10.64.0.0/20"]
        alb["public<br/>ALB 보안 그룹"] -->|TCP 8080| app["app<br/>주문 API 보안 그룹"]
        app -->|TCP 5432| db["db<br/>PostgreSQL 보안 그룹"]
    end
```

화살표는 허용할 연결입니다. 이번에는 네트워크와 보안 규칙, DB 서브넷 그룹까지 구축합니다. 로드 밸런서(ALB), 앱 서버, RDS 인스턴스는 이후에 배포합니다.

## 요구사항 10개

| 순서 | 요구사항 | 완료 기준 |
| --- | --- | --- |
| 01 | 개발망을 분리하고 트래픽을 기록한다 | VPC 1개, 기본 보안 그룹 규칙 0개, VPC Flow Logs 활성화 |
| 02 | 한 가용 영역에 의존하지 않도록 주소를 배정한다 | 사용 가능한 AZ 2곳과 겹치지 않는 대역 6개 확인 |
| 03 | 외부 요청을 받을 자리를 확보한다 | AZ마다 `public` 서브넷 1개 |
| 04 | 주문 API를 외부 진입점과 분리한다 | AZ마다 `app` 서브넷 1개, 공인 IP 자동 할당 끔 |
| 05 | 주문 데이터를 별도 계층에 둔다 | AZ마다 `db` 서브넷 1개, DB 전용 라우팅 테이블 연결 |
| 06 | 인터넷 경로를 진입점으로 한정한다 | `public`에만 인터넷 게이트웨이(IGW) 기본 경로 존재 |
| 07 | 테스트 PC 한 대에서만 HTTPS를 허용한다 | ALB 보안 그룹의 수신 규칙이 IPv4 `/32`에서 TCP 443으로 한정 |
| 08 | 주문 API는 ALB에서만 요청을 받는다 | ALB → 앱 보안 그룹 간 TCP 8080 송수신 허용 |
| 09 | 주문 DB에는 앱만 연결한다 | 앱 → DB 보안 그룹 간 TCP 5432 송수신 허용 |
| 10 | RDS가 사용할 위치를 제한한다 | DB 서브넷 그룹에 두 AZ의 `db` 서브넷만 포함 |

<details>
<summary>주소 배정 · 두 AZ에 서브넷 6개를 나누는 방법</summary>

| 계층 | 서울 AZ a | 서울 AZ c | 인터넷 기본 경로 |
| --- | --- | --- | --- |
| public | `10.64.0.0/24` | `10.64.1.0/24` | IGW |
| app | `10.64.4.0/24` | `10.64.5.0/24` | 없음 |
| db | `10.64.8.0/24` | `10.64.9.0/24` | 없음 |

`/20`을 `/24` 16개로 나누고 6개를 먼저 씁니다. 한 서브넷에서 [AWS 예약 주소 5개](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)를 빼면 251개를 쓸 수 있습니다. 예를 들어 첫 앱 대역은 `cidrsubnet("10.64.0.0/20", 4, 4)`입니다.

세 계층은 VPC 내부 경로로 연결됩니다. **서브넷을 나누는 것만으로는 ALB가 DB에 직접 접근하는 것을 막을 수 없습니다.** 그래서 09단계에서 DB의 수신 대상을 앱 보안 그룹으로 제한합니다.

</details>

<details>
<summary>설계 근거 · AWS Well-Architected와 서비스별 가이드</summary>

| 적용 범위 | 공식 기준 | 이 실습의 선택 |
| --- | --- | --- |
| 시작 전 | [SEC01-BP01 계정 분리](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec01-bp01.html) | 관리·운영 계정과 분리된 개발 계정 하나 사용 |
| 01 | [Security Hub EC2.2와 EC2.6](https://docs.aws.amazon.com/securityhub/latest/userguide/ec2-controls.html) | 기본 보안 그룹 비우기, 허용·거부 흐름을 S3에 기록 |
| 02–05 | [REL02 주소 계획](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/plan-your-network-topology.html) · [REL10-BP01 다중 위치](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel10-bp01.html) | 서울 리전, 두 AZ, 계층당 두 개의 /24 |
| 06–09 | [SEC05-BP02 통신 제한](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec05-bp02.html) · [VPC 라우팅](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html) · [ALB 보안 그룹](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-update-security-groups.html) | 테스트 PC 한 대와 지정 포트만 허용. 앱과 DB에 NAT 경로 없음 |
| 10 | [RDS DB 서브넷 그룹](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html) | 두 AZ에 DB 배치 후보 확보. 실제 Multi-AZ 동작은 DB 배포 후 확인 |

단계 수와 순서, 대역, 포트는 이 실습에서 정했습니다. 실제 설계에서는 조직의 IP 할당 내역과 연결할 사내망, 예상 트래픽, 서비스별 복구 목표를 먼저 확인합니다.

</details>

**[아키텍처 구축 →](BUILD.md)**
