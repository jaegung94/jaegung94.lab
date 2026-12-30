# 쇼핑몰 개발 환경

[아키텍처 설계](../../../README.md) · [아키텍처 구축](../../../BUILD.md)

서울 리전의 개발 전용 계정에서 하나의 VPC를 관리합니다. 실습 단계와 계정은 [입력값](terraform.tfvars.example)으로, 상태 저장소는 [S3 설정](backend.hcl.example)으로 지정합니다. [출력](outputs.tf)에 네트워크 ID와 DB 서브넷 그룹 이름이 표시됩니다.

[서브넷](../../modules/subnet-tier/README.md) · [보안 그룹 연결](../../modules/sg-link/README.md) · [단계별 테스트](tests/network.tftest.hcl)
