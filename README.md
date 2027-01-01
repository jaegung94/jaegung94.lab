# jaegung94.lab

서버 한 대에서 시작해 서비스 배포와 GPU 클러스터 운영까지, 인프라를 설계하고 장애를 다루는 과정을 기록합니다.

## 운영 방법론

세 분야는 설계 선택과 운영 기준을 설명합니다. 각 분야의 방법론 글에서 판단 순서를 살펴보고, 목차에 있는 기술별 글로 들어가 구체적인 동작과 예외를 확인할 수 있습니다.

| 분야 | 다루는 질문 |
| --- | --- |
| [01 · Traditional Infra](01-traditional-infra/README.md) | 요청이 서버와 네트워크, 디스크를 어떻게 지나고 장애가 나면 데이터는 어떻게 지킬까? |
| [02 · DevOps & Platform](02-devops-platform/README.md) | 여러 팀이 서비스를 자주 배포하면서도 변경의 영향을 어떻게 제한할까? |
| [03 · AI Infrastructure](03-ai-infrastructure/README.md) | GPU를 여러 작업에 나눠 쓰며 학습 처리량과 추론 응답 시간을 어떻게 관리할까? |

- [같은 장애로 보는 세 분야의 조직 구조와 운영 문화](TEAMS.md) · 사진 검색 결과가 틀렸을 때 누가 배포를 멈추고, 무엇을 확인한 뒤 다시 열까?
- [물리 서버 점검과 복구](01-traditional-infra/METHODS.md) · 용량과 정족수, 성능 진단, 복원 시점
- [배포 범위와 중단 기준](02-devops-platform/METHODS.md) · 카나리 비교, 용량 여유, 데이터 호환
- [Terraform 모듈 설계](02-devops-platform/03-infrastructure-as-code/MODULES.md) · 소유권, 입력과 출력, 변경 검증
- [Terraform 변경관리](02-devops-platform/03-infrastructure-as-code/CHANGE-MANAGEMENT.md) · 코드 작성자, PR 검토자, 운영 승인자와 AWS 실행 역할
- [GPU 용량과 운영 봇](03-ai-infrastructure/METHODS.md) · 학습·추론 병목, 장애 비용, 근거의 유효 시간

## 실습

[실습실](labs/README.md)에서는 [점검 승인](labs/01-maintenance/README.md), [배포 판단](labs/02-canary/README.md), [학습 지연](labs/03-training/README.md), [운영 봇의 게시 조건](labs/04-ops-review/README.md)을 가상 기록으로 검토합니다.

[Terraform 코드 실습](labs/terraform/README.md)은 서브넷 주소 설계부터 AWS S3 송신 경로까지 두 모듈을 조합하고 경계값을 시험하는 과정입니다.

[운영 PR 심사 실습](labs/terraform/change-management/README.md)에서는 세 번째 서브넷 추가 요청을 받아 코드 변경과 실행 계획을 대조합니다. 승인 뒤 긴급 변경이 끼어들거나 일부 작업만 성공했을 때 누구에게 판단을 넘길지도 정합니다.

[AWS 배포 리허설](labs/terraform/delivery/README.md)에서는 계정 없이 승인과 중단 조건을 시험합니다. 별도 실습 계정에서 쓰는 [당직자 런북](labs/terraform/delivery/RUNBOOK.md)은 승인 한 번으로 계획 대조부터 AWS 경로 확인까지 이어지는 과정을 다룹니다.

## 운영 상황에서 시작하기

- **물리 서버 한 대를 비워야 할 때** [가상 머신 배치](01-traditional-infra/06-virtualization/README.md) → [전원·네트워크 점검](01-traditional-infra/12-operations/README.md) → [순차 변경 자동화](02-devops-platform/04-configuration-management/README.md)
- **클라우드에서 특정 요청만 끊길 때** [AWS VPC와 송신 경로](02-devops-platform/02-aws/README.md) → [관측 데이터 대조](02-devops-platform/10-observability/README.md) → [SLO와 대응 판단](02-devops-platform/11-sre/README.md)
- **GPU 학습이 중단됐을 때** [물리적 연결 경로](03-ai-infrastructure/03-gpu-server/README.md) → [완전한 체크포인트](03-ai-infrastructure/05-ai-storage/README.md) → [학습 재개와 장비 복귀](03-ai-infrastructure/14-ai-operations/README.md)
- **기존 DevOps 업무에 AI를 적용할 때** [인프라 변경 검토](02-devops-platform/03-infrastructure-as-code/README.md) → [운영 보조 봇의 가상 사례 다섯 가지](03-ai-infrastructure/15-ai-for-operations/README.md) → [모델과 데이터 접근 통제](03-ai-infrastructure/13-ai-security/README.md)

각 글의 환경과 버전은 본문에 표시했습니다. 예시 수치와 재구성한 출력은 판단을 연습하기 위한 자료입니다. 운영 보조 봇의 실제 연동이나 적용 성과를 전제로 하지 않습니다.
