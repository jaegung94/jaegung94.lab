[jaegung94.lab](../../README.md) / [주제별 서가](../../README.md#주제별-서가)

# 클라우드와 자동화

서버 한 대를 띄우기 전에 네트워크를 나누고, 여러 팀이 인프라를 함께 쓰기 시작하면 계정과 배포 권한을 나눕니다. 지금 설계 중인 범위부터 골라 보세요.

| 실습 안내서 | 궁금한 내용부터 읽기 |
| --- | --- |
| **[AWS](aws-basic/README.md)** | [VPC의 주소 범위와 서브넷 크기는 어떻게 정할까?](aws-basic/docs/network/vpc-subnet-design.md) |
| **[AWS 아키텍처](architecture-basic/README.md)** | [서비스와 환경별로 계정을 어디까지 나눌까?](architecture-basic/docs/01-guides/03-account-strategy.md) |
| **[Terraform 모듈](terraform-practice/README.md)** | [여러 환경에서 쓸 모듈은 어떻게 만들까?](terraform-practice/docs/01-guide/module-build-guide.md) |
| **[Terraform 저장소 설계](terraform-test-1/README.md)** | [같은 VPC를 쓰는 두 서비스는 언제 함께 검증할까?](terraform-test-1/README.md#결제-승인과-정산을-따라가기) |
| **[Ansible 기초](ansible-practice/README.md)** | [플레이북을 실행할 서버를 어떻게 묶을까?](ansible-practice/docs/01-basics/02_inventory.md) |
| **[Ansible 서버 운영](ansible-test-1/README.md)** | [2,000대 중 수집에 실패하거나 누락된 서버를 어떻게 찾을까?](ansible-test-1/scenarios/collection.md) |
| **[NVIDIA GPU](nvidia-basic/README.md)** | [GPU 사용률과 메모리 점유율을 어디서 볼까?](nvidia-basic/docs/02-nvidia-smi/nvidia-smi-basics.md) |

## 이어서 해 볼 실험

[공유 네트워크 실험](../README.md#공유-네트워크)에서 결제와 정산의 배포 대상을 비교한 뒤, [VPC 설계](aws-basic/docs/network/vpc-subnet-design.md)에서 두 서비스가 쓸 주소 범위를 정해 보세요.

서비스가 늘어난 뒤 주소를 나누는 방법은 [다섯 서비스의 VPC 설계표](../projects/cloud-portfolio/docs/service-network-architecture.md)에서 비교해 보세요.

<details>
<summary>문서 목차와 실습 파일 모아 보기</summary>

**AWS** · [문서](aws-basic/docs/README.md) · [실습 파일](aws-basic/ops/README.md) · [원본 가이드](aws-basic/assistant-guide.md)<br>
EC2, EKS, VPC, 보안, 비용과 자동화 예제

**AWS 아키텍처** · [문서](architecture-basic/docs/README.md) · [실습 파일](architecture-basic/ops/README.md) · [원본 가이드](architecture-basic/assistant-guide.md)<br>
멀티 계정 아키텍처, 가용성 설계와 부하 실험

**Terraform 모듈** · [문서](terraform-practice/docs/README.md) · [실습 파일](terraform-practice/ops/README.md) · [원본 가이드](terraform-practice/assistant-guide.md)<br>
AWS 모듈, Terragrunt 환경, 랜딩 존과 EKS 구성

**Terraform 저장소 설계** · [문서](terraform-test-1/docs/) · [예제](terraform-test-1/examples/) · [스크립트](terraform-test-1/scripts/) · [테스트](terraform-test-1/tests/)<br>
거버넌스, 공통 모듈, 서비스별 저장소 분리와 변경 감지

**Ansible 기초** · [문서](ansible-practice/docs/README.md) · [실습 파일](ansible-practice/ops/README.md) · [원본 가이드](ansible-practice/assistant-guide.md)<br>
환경별 인벤토리, 플레이북과 역할 기반 서버 구성

**Ansible 서버 운영** · [수집 플레이북](ansible-test-1/collect.yml) · [보고서 양식](ansible-test-1/templates/fleet.jsonl.j2) · [정비 절차](ansible-test-1/maintenance.md)<br>
자산 수집과 재시도, 서비스별 패키지 설치, 커널 패치 중단과 복구

**NVIDIA GPU** · [문서](nvidia-basic/docs/README.md) · [실습 파일](nvidia-basic/ops/README.md) · [원본 가이드](nvidia-basic/assistant-guide.md)<br>
GPU 드라이버, nvidia-smi, DCGM 기반 진단

</details>

## Terraform에서 Ansible까지

1. [Terraform의 서비스별 계정과 EC2 태그](terraform-test-1/docs/ansible-inventory.md)에서 결제 웹 서버를 고르는 조건을 확인합니다.
2. [Ansible 인벤토리](ansible-practice/ops/inventories/README.md)에서 고정된 서버 목록과 AWS에서 조회하는 목록의 차이를 살펴봅니다.
3. [서버 2,000대의 자산 수집](ansible-test-1/collection.md)에서 원장과 실제 수집 결과를 대조하고 재시도 대상을 정합니다.

## 두 Terraform 예제의 쓰임

- [모듈 예제](terraform-practice/ops/modules/)에서 특정 AWS 리소스를 찾고 [EKS 개발망 변형](terraform-practice/ops/modules/eks/variants/README.md)을 비교할 수 있습니다.
- [서비스별 배포 구조](terraform-test-1/README.md)에서는 플랫폼 팀과 서비스 팀의 책임을 나누는 방법을 살펴봅니다. `scripts/export-*.py`는 Git 커밋을 입력으로 사용합니다. 워크플로 예제는 하위 폴더에 있어 이 저장소에서 자동 실행되지 않습니다.
- [인벤토리](ansible-practice/ops/inventories/)에는 입력 양식만 있습니다. 예제의 계정, 리전, 호스트, 상태 저장소를 검토하고 별도 실습 환경을 사용하세요.

[첫 실험 노트](../README.md) · [원본 커밋](../../SOURCES.md)
