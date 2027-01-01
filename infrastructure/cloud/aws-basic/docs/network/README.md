# Network Docs

VPC, 서브넷, 로드밸런서, Transit Gateway, Route 53, VPC Endpoint, Flow Logs 문서를 모아둔 폴더입니다.

## 범위

- VPC/Subnet 주소 설계와 사설 네트워크 접근
- ALB/NLB 선택, 보안 그룹, Target Group 운영
- TGW, Route 53 Failover, VPC Endpoint 구성
- Flow Logs 기반 경로 추적과 네트워크 장애 분석

## 문서 목록

| 문서 | 설명 |
|------|------|
| [aws-transit-gateway.md](aws-transit-gateway.md) | Transit Gateway 구조와 라우팅 운영 |
| [elb-overview-selection.md](elb-overview-selection.md) | ALB/NLB/GWLB 선택 기준 |
| [nlb-ec2-port-forwarding.md](nlb-ec2-port-forwarding.md) | NLB에서 EC2 포트 포워딩 구성 |
| [nlb-security-group-best-practice.md](nlb-security-group-best-practice.md) | NLB 보안 그룹 운영 기준 |
| [route53-failover-routing.md](route53-failover-routing.md) | Route 53 Failover Routing 구성 |
| [vpc-endpoint.md](vpc-endpoint.md) | Gateway/Interface Endpoint 선택과 구성 |
| [vpc-flow-logs-analysis.md](vpc-flow-logs-analysis.md) | Flow Logs 설정과 Athena 분석 |
| [vpc-flow-logs-path-monitoring.md](vpc-flow-logs-path-monitoring.md) | DX, TGW, NLB, EC2 구간별 Flow Logs 관찰 |
| [vpc-private-dnf-repo.md](vpc-private-dnf-repo.md) | Private Subnet에서 DNF/YUM 패키지 설치 |
| `vpc-subnet-design.md` | VPC와 Subnet 주소 설계 전략 |

## 함께 볼 문서

- `../../ops/cli/vpc-queries.sh`
- `../../ops/sdk/vpc_queries.py`
