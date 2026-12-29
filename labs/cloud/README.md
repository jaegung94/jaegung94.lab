[jaegung94.lab](../../README.md) / [Infrastructure](../infrastructure/README.md)

# 클라우드

| 분야 | 실습 |
| --- | --- |
| [AWS 아키텍처](architecture-basic/README.md) | [서비스와 환경별 계정 분리](architecture-basic/docs/01-guides/03-account-strategy.md) |
| [AWS 네트워크](aws-basic/README.md) | [VPC 주소 범위와 서브넷 크기 계산](aws-basic/docs/network/vpc-subnet-design.md) |
| [GPU 서버](nvidia-basic/README.md) | [GPU 사용률과 메모리 점유율 점검](nvidia-basic/docs/02-nvidia-smi/nvidia-smi-basics.md) |

## 서브넷 설계 검토

[쇼핑몰 운영 환경](../projects/cloud-portfolio/terraform/services/commerce/prod/main.tf)의 VPC 대역은 `10.65.0.0/16`입니다. [공통 모듈](../projects/cloud-portfolio/terraform/modules/service-vpc/main.tf)에서 `cidrsubnet(var.vpc_cidr, 3, 0)`으로 계산한 첫 Pod 서브넷은 `10.65.0.0/19`입니다.

[서비스별 주소 설계표](../projects/cloud-portfolio/docs/service-network-architecture.md#commerce-prod-example)에서 다른 가용 영역과 대역이 겹치지 않는지 비교할 수 있습니다.

## 구성 자동화

[Terraform 모듈](terraform-practice/README.md) · [저장소 설계](terraform-test-1/README.md) · [Ansible 인벤토리](ansible-practice/README.md) · [서버 운영](ansible-test-1/README.md)

[변경 범위와 검증 절차](../automation/README.md)에서 네트워크 소유자와 배포 대상의 관계를 확인합니다.
