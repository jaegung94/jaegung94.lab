# jaegung94.lab

## 운영 방법론

세 분야의 순서는 시대적·기술적 변화에 따라 인프라 운영이 전통적인 기반에서 DevOps·SRE·Platform을 거쳐 AI Infra·Agent Ops로 확장되어 온 흐름을 반영합니다. 세 분야는 설계 선택과 운영 기준을 설명합니다. 각 분야의 방법론 글에서 판단 순서를 살펴보고, 목차에 있는 기술별 글로 들어가 구체적인 동작과 예외를 확인할 수 있습니다.

| 분야 | 내용 |
| --- | --- |
| [01 · Traditional Infra](01-traditional-infra/README.md) | 컴퓨터 구조와 운영체제, Linux, 네트워크·스토리지, 가상화, 웹·데이터베이스, 보안, 고가용성·백업과 장애 복구 등 물리 기반 인프라 운영 |
| [02 · DevOps · SRE · Platform](02-devops-sre-platform/README.md) | 클라우드와 AWS, IaC·구성 관리, 컨테이너·Kubernetes, CI/CD·GitOps, 관측성·SRE, 플랫폼 엔지니어링과 보안·비용 관리 |
| [03 · AI Infra · Agent Ops](03-ai-infra-agent-ops/README.md) | GPU 서버·네트워크·스토리지와 클러스터, 분산 학습·모델 서빙·LLM 추론, MLOps와 AI·에이전트를 활용한 인프라 운영 |

## 실습

[실습실](labs/README.md)에서는 [점검 승인](labs/01-maintenance/README.md), [배포 판단](labs/02-canary/README.md), [학습 지연](labs/03-training/README.md), [운영 봇의 게시 조건](labs/04-ops-review/README.md)을 가상 기록으로 검토합니다.

[Terraform 코드 실습](labs/terraform/README.md)은 서브넷 주소 설계부터 AWS S3 송신 경로까지 두 모듈을 조합하고 경계값을 시험하는 과정입니다.

[운영 PR 심사 실습](labs/terraform/change-management/README.md)에서는 세 번째 서브넷 추가 요청을 받아 코드 변경과 실행 계획을 대조합니다. 승인 뒤 긴급 변경이 끼어들거나 일부 작업만 성공했을 때 누구에게 판단을 넘길지도 정합니다.

[AWS 배포 리허설](labs/terraform/delivery/README.md)에서는 계정 없이 승인과 중단 조건을 시험합니다. 별도 실습 계정에서 쓰는 [당직자 런북](labs/terraform/delivery/RUNBOOK.md)은 승인 한 번으로 계획 대조부터 AWS 경로 확인까지 이어지는 과정을 다룹니다.

## 운영 상황에서 시작하기

- **물리 서버 한 대를 비워야 할 때** [가상 머신 배치](01-traditional-infra/06-virtualization/README.md) → [전원·네트워크 점검](01-traditional-infra/12-operations/README.md) → [순차 변경 자동화](02-devops-sre-platform/04-configuration-management/README.md)
- **클라우드에서 특정 요청만 끊길 때** [AWS VPC와 송신 경로](02-devops-sre-platform/02-aws/README.md) → [관측 데이터 대조](02-devops-sre-platform/10-observability/README.md) → [SLO와 대응 판단](02-devops-sre-platform/11-sre/README.md)
- **GPU 학습이 중단됐을 때** [물리적 연결 경로](03-ai-infra-agent-ops/03-gpu-server/README.md) → [완전한 체크포인트](03-ai-infra-agent-ops/05-ai-storage/README.md) → [학습 재개와 장비 복귀](03-ai-infra-agent-ops/14-ai-operations/README.md)
- **기존 DevOps 업무에 AI를 적용할 때** [인프라 변경 검토](02-devops-sre-platform/03-infrastructure-as-code/README.md) → [운영 보조 봇의 가상 사례 다섯 가지](03-ai-infra-agent-ops/15-ai-for-operations/README.md) → [모델과 데이터 접근 통제](03-ai-infra-agent-ops/13-ai-security/README.md)

각 글의 환경과 버전은 본문에 표시했습니다. 예시 수치와 재구성한 출력은 판단을 연습하기 위한 자료입니다. 운영 보조 봇의 실제 연동이나 적용 성과를 전제로 하지 않습니다.
