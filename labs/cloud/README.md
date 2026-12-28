# AWS와 인프라 자동화

[전체 목차](../../README.md) · [원본 커밋](../../SOURCES.md)

| 학습 순서 | 실습에서 다루는 내용 | 자료 |
| --- | --- | --- |
| 1. [aws-basic](aws-basic/README.md) | EC2, EKS, VPC, 보안, 비용과 자동화 예제 | [문서](aws-basic/docs/README.md) · [실습 파일](aws-basic/ops/README.md) · [원본 가이드](aws-basic/assistant-guide.md) |
| 2. [architecture-basic](architecture-basic/README.md) | 멀티 계정 아키텍처, 가용성 설계와 부하 실험 | [문서](architecture-basic/docs/README.md) · [실습 파일](architecture-basic/ops/README.md) · [원본 가이드](architecture-basic/assistant-guide.md) |
| 3. [terraform-practice](terraform-practice/README.md) | AWS 모듈, Terragrunt 환경, 랜딩 존과 EKS 구성 | [문서](terraform-practice/docs/README.md) · [실습 파일](terraform-practice/ops/README.md) · [원본 가이드](terraform-practice/assistant-guide.md) |
| 4. [terraform-test-1](terraform-test-1/README.md) | 거버넌스, 공통 모듈, 서비스별 저장소 분리와 변경 감지 | [문서](terraform-test-1/docs/) · [예제](terraform-test-1/examples/) · [스크립트](terraform-test-1/scripts/) · [테스트](terraform-test-1/tests/) |
| 5. [ansible-practice](ansible-practice/README.md) | 환경별 인벤토리, 플레이북과 역할 기반 서버 구성 | [문서](ansible-practice/docs/README.md) · [실습 파일](ansible-practice/ops/README.md) · [원본 가이드](ansible-practice/assistant-guide.md) |
| 6. [nvidia-basic](nvidia-basic/README.md) | GPU 드라이버, nvidia-smi, DCGM 기반 진단 | [문서](nvidia-basic/docs/README.md) · [실습 파일](nvidia-basic/ops/README.md) · [원본 가이드](nvidia-basic/assistant-guide.md) |

## 두 Terraform 예제의 쓰임

- [모듈 예제](terraform-practice/ops/modules/)에서 특정 AWS 리소스를 찾고 [EKS 개발망 변형](terraform-practice/ops/modules/eks/variants/README.md)을 비교할 수 있습니다.
- [서비스별 배포 구조](terraform-test-1/README.md)에서는 플랫폼 팀과 서비스 팀의 책임을 나누는 방법을 살펴봅니다. `scripts/export-*.py`는 Git 커밋을 입력으로 사용합니다. 워크플로 예제는 하위 폴더에 있어 이 저장소에서 자동 실행되지 않습니다.
- [인벤토리](ansible-practice/ops/inventories/)에는 입력 양식만 있습니다. 예제의 계정, 리전, 호스트, 상태 저장소를 검토하고 별도 실습 환경을 사용하세요.
