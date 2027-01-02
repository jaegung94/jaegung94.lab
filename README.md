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
| [AWS Terraform 모듈 설계하기](labs/terraform/README.md) | 서브넷 주소 설계부터 AWS S3 경로와 읽기 정책까지 두 모듈을 조합해 경계값을 검토 |
| [운영 PR 심사하기](labs/terraform/change-management/README.md) | 서브넷 추가 요청의 코드 변경과 실행 계획을 대조하고 긴급 변경·부분 실패 시 인계를 검토 |
| [AWS 배포 리허설하기](labs/terraform/delivery/README.md) | 계정 없이 승인과 중단 조건을 시험하고, 별도 실습 계정의 [당직자 반복](labs/terraform/delivery/RUNBOOK.md)에서는 계획부터 경로 확인까지 검토 |
| [AWS FinOps](labs/aws-finops.md) | 계정별 비용 추이와 태그를 분석해 공용비를 배분하고 월말 예산 예측, 사용량·요금 최적화와 정기 검토 기준을 설계 |
| [AWS 보안 아키텍처 설계](labs/aws-security-architecture.md) | 주문 API의 계정·권한, 네트워크 경계와 로그 수집을 설계하고 가상 검증 기록으로 배포 승인 여부를 판단 |
| [AWS 옵저버빌리티 설계하기](labs/aws-observability.md) | 가상 주문 API의 SLO·신호 수집·대시보드·알림과 조사 경로를 설계하고 테스트 계정 신호와 비교 |

## 운영 상황에서 시작하기

- **물리 서버 한 대를 비워야 할 때** [가상 머신 배치](01-traditional-infra/06-virtualization/README.md) → [전원·네트워크 점검](01-traditional-infra/12-operations/README.md) → [순차 변경 자동화](02-devops-sre-platform/04-configuration-management/README.md)
- **클라우드에서 특정 요청만 끊길 때** [AWS VPC와 송신 경로](02-devops-sre-platform/02-aws/README.md) → [관측 데이터 대조](02-devops-sre-platform/10-observability/README.md) → [SLO와 대응 판단](02-devops-sre-platform/11-sre/README.md)
- **GPU 학습이 중단됐을 때** [물리적 연결 경로](03-ai-infra-agent-ops/03-gpu-server/README.md) → [완전한 체크포인트](03-ai-infra-agent-ops/05-ai-storage/README.md) → [학습 재개와 장비 복귀](03-ai-infra-agent-ops/14-ai-operations/README.md)
- **기존 DevOps 업무에 AI를 적용할 때** [인프라 변경 검토](02-devops-sre-platform/03-infrastructure-as-code/README.md) → [운영 보조 봇의 가상 사례 다섯 가지](03-ai-infra-agent-ops/15-ai-for-operations/README.md) → [모델과 데이터 접근 통제](03-ai-infra-agent-ops/13-ai-security/README.md)

각 글의 환경과 버전은 본문에 표시했습니다. 예시 수치와 재구성한 출력은 판단을 연습하기 위한 자료입니다. 운영 보조 봇의 실제 연동이나 적용 성과를 전제로 하지 않습니다.
