[← Lab](../README.md) · [이전 분야 · Traditional Infra](../01-traditional-infra/README.md) · [다음 분야 · AI Infra · Agent Ops →](../03-ai-infra-agent-ops/README.md)

# DevOps · SRE · Platform

주소 하나를 바꿨는데 여러 팀의 배포가 멈췄다고 하자. 어느 팀이 그 주소를 썼을까? 바꾸기 전에 알아낼 방법은 없었을까? 클라우드에서 서비스를 만들고, 코드로 바꾸고, 영향이 커지기 전에 멈추는 과정을 살펴본다. 각 글의 운영 상황과 숫자는 가상 예시다.

## DevOps · SRE · Platform 운영 방법론

[배포를 어디까지 허용하고 언제 멈출까](METHODS.md)에서 일부 사용자에게만 먼저 배포하는 카나리 방식을 다룬다. 그대로 둔 사용자와 비교해야 새 버전의 영향을 가려낼 수 있다.

Terraform은 필요한 인프라를 코드로 적어 두고 실제 환경과의 차이를 반영하는 도구다. [Terraform 모듈 설계](03-infrastructure-as-code/MODULES.md)에서 여러 팀이 함께 쓸 코드를 나누는 기준을 정한다.

[Terraform 변경관리](03-infrastructure-as-code/CHANGE-MANAGEMENT.md)에서는 서비스팀의 요청이 플랫폼팀의 코드 검토와 당직자의 운영 판단을 거쳐 AWS에 적용되는 과정을 살펴본다.

[세 분야의 조직과 운영 문화](../TEAMS.md)에서는 배포 도구가 성공을 알렸는데도 검색 결과가 틀렸을 때 서비스팀과 플랫폼팀이 어떻게 대응하는지 살펴본다.

## 인프라를 정의하고 변경하기

| 글 | 핵심 질문 |
| --- | --- |
| [01 · 클라우드 아키텍처와 장애 격리](01-cloud-architecture/README.md) | 가용 영역 하나가 사라져도 서비스가 버틸 수 있을까? |
| [02 · AWS VPC와 송신 경로](02-aws/README.md) | 다른 영역의 장애가 인터넷 송신에 영향을 주는 이유는 무엇일까? |
| [03 · Terraform 상태와 변경 설계](03-infrastructure-as-code/README.md) | 자원 주소를 바꿀 때 불필요한 교체를 어떻게 찾을까? |
| [04 · Ansible 구성 관리와 순차 변경](04-configuration-management/README.md) | 일부 서버에서 실패하면 어느 단계에서 멈춰야 할까? |

## 실행 환경과 배포 경로

| 글 | 핵심 질문 |
| --- | --- |
| [05 · 컨테이너 이미지와 쓰기 경로](05-containers/README.md) | 컨테이너를 교체하면 어떤 데이터가 남을까? |
| [06 · Kubernetes 배치와 롤링 업데이트](06-kubernetes/README.md) | 노드에 여유가 있는데도 교체가 멈추는 이유는 무엇일까? |
| [07 · CI/CD와 점진 배포](07-ci-cd/README.md) | 새 버전의 영향 범위를 어떻게 줄일까? |
| [08 · GitOps와 상태 조정](08-gitops/README.md) | 긴급 조치를 한 뒤 선언과 실제 상태를 어떻게 맞출까? |
| [09 · 서비스 네트워크와 트래픽 전환](09-networking/README.md) | 서비스 주소에서 준비된 Pod까지 요청이 어떻게 도달할까? |

## 운영을 측정하고 팀에 제공하기

| 글 | 핵심 질문 |
| --- | --- |
| [10 · 관측 데이터와 장애 진단](10-observability/README.md) | 서비스 장애와 수집 경로의 장애를 어떻게 구분할까? |
| [11 · SRE와 오류 예산](11-sre/README.md) | 현재 오류가 지속되면 배포를 멈춰야 할까? |
| [12 · 내부 개발자 플랫폼 설계](12-platform-engineering/README.md) | 생성 요청이 중간에 실패하면 누가 어디서 이어받을까? |
| [13 · 배포 경로와 공급망 보안](13-devsecops/README.md) | 어떤 코드와 권한으로 만든 결과물이 운영 중일까? |
| [14 · FinOps와 서비스 단위 비용](14-finops/README.md) | 전체 지출과 작업 한 건당 비용이 다르게 움직인 이유는 무엇일까? |

## 클라우드 변경 전후에 함께 볼 글

| 상황 | 근거를 모으는 순서 | AI가 정리할 수 있는 부분 |
| --- | --- | --- |
| 외부 API 호출 오류 | [송신 경로](02-aws/README.md) → [라우팅 변경 계획](03-infrastructure-as-code/README.md) → [실제 반영 상태](08-gitops/README.md) | [계획과 적용 기록 구분](../03-ai-infra-agent-ops/15-ai-for-operations/README.md#인프라-변경-검토) |
| 빌드 재시도 뒤 배포 판단 | [CI/CD 실행 이력](07-ci-cd/README.md) → [산출물 출처](13-devsecops/README.md) | [검사 결과와 배포 대상 대조](../03-ai-infra-agent-ops/15-ai-for-operations/README.md#배포-파이프라인) |
| 배포 이후 경보 폭주 | [수집 상태](10-observability/README.md) → [오류 예산](11-sre/README.md) | [영역·버전별 영향 비교](../03-ai-infra-agent-ops/15-ai-for-operations/README.md#장애-대응) |
| 유휴 서버 감축 제안 | [영역 손실 시 용량](01-cloud-architecture/README.md) → [사용량과 비용](14-finops/README.md) | [축소안의 전제 검토](../03-ai-infra-agent-ops/15-ai-for-operations/README.md#비용과-용량) |

마지막 열은 읽기만 하는 가상 봇의 역할이다. 승인과 실행은 분리한다.

## 운영 연습

[카나리 확대 판단](../labs/02-canary/README.md) · 요청 구성을 같게 맞춘 뒤 배포 여부를 결정한다.

[Terraform 모듈 실습](../labs/terraform/README.md) · 주소 계획과 AWS 경로를 두 모듈로 나누어 조합하고, 실패해야 하는 입력까지 검토한다.

[운영 PR 심사 실습](../labs/terraform/change-management/README.md) · 어떤 승인까지 유효한지 판정하고 일부만 적용된 상태에서 다음 작업을 정한다.

[AWS 배포 리허설](../labs/terraform/delivery/README.md) · 계정 없이 승인과 중단을 연습한다.

[처음부터 읽기](01-cloud-architecture/README.md) · [이 배포 방식을 모델에 적용하기](../03-ai-infra-agent-ops/09-model-serving/README.md)
