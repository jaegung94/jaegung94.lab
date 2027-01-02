# jaegung94.lab

## 운영 방법론

세 분야의 순서는 시대적·기술적 변화에 따라 인프라 운영이 전통적인 기반에서 DevOps·SRE·Platform을 거쳐 AI Infra·Agent Ops로 확장되어 온 흐름을 반영합니다. 세 분야는 설계 선택과 운영 기준을 설명합니다. 각 분야의 방법론 글에서 판단 순서를 살펴보고, 목차에 있는 기술별 글로 들어가 구체적인 동작과 예외를 확인할 수 있습니다.

| 분야 | 내용 |
| --- | --- |
| [01 · Traditional Infra](01-traditional-infra/README.md) | 컴퓨터 구조와 운영체제, Linux, 네트워크·스토리지, 가상화, 웹·데이터베이스, 보안, 고가용성·백업과 장애 복구 등 물리 기반 인프라 운영 |
| [02 · DevOps · SRE · Platform](02-devops-sre-platform/README.md) | 클라우드와 AWS, IaC·구성 관리, 컨테이너·Kubernetes, CI/CD·GitOps, 관측성·SRE, 플랫폼 엔지니어링과 보안·비용 관리 |
| [03 · AI Infra · Agent Ops](03-ai-infra-agent-ops/README.md) | GPU 서버·네트워크·스토리지와 클러스터, 분산 학습·모델 서빙·LLM 추론, MLOps와 AI·에이전트를 활용한 인프라 운영 |

## 실습

AWS 관련 실습부터 정리합니다. 전체 자료는 [실습실](labs/README.md)에서 볼 수 있습니다.

| 실습 | 내용 |
| --- | --- |
| [AWS Terraform 모듈 설계하기](labs/terraform/README.md) | 서브넷과 S3 경로를 두 모듈로 나누고 입력·출력, 환경별 상태와 CI/CD 승인 절차를 설계 |
| [AWS 배포 리허설하기](labs/terraform/delivery/README.md) | 계정 없이 승인과 중단 조건을 시험하고, 별도 실습 계정의 [당직자 반복](labs/terraform/delivery/RUNBOOK.md)에서는 계획부터 경로 확인까지 검토 |
| [AWS FinOps](labs/aws-finops.md) | 개발·스테이징 EC2의 태그별 중지·시작 예약과 업무 복귀를 점검하고 크기 조정, 유휴 자원 정리, 비용 알림과 약정을 검토 |
| [AWS 보안 아키텍처 설계](labs/aws-security-architecture.md) | 주문 API의 계정·권한, 네트워크 경계와 로그 수집을 설계하고 가상 검증 기록으로 배포 승인 여부를 판단 |
| [AWS 옵저버빌리티 설계하기](labs/aws-observability.md) | 가상 주문 API의 SLO·신호 수집·대시보드·알림과 조사 경로를 설계하고 테스트 계정 신호와 비교 |
