[← Lab](../README.md) · [이전 분야 · Traditional Infra](../01-traditional-infra/README.md) · [다음 분야 · AI Infra · Agent Ops →](../03-ai-infra-agent-ops/README.md)

# DevOps · SRE · Platform

## DevOps · SRE · Platform 운영 방법론

| 구분 | 운영 방식 | 관련 문서 |
| --- | --- | --- |
| 인프라 설계 | 함께 변경하고 복구하는 자원을 Terraform 모듈로 묶는다. 여러 팀이 지킬 공통 규칙과 환경마다 다른 입력값을 구분한다. | [Terraform 모듈 설계](03-infrastructure-as-code/MODULES.md) |
| 조직과 역할 | 서비스팀은 배포 결과와 장애 대응을 책임진다. 플랫폼팀은 각 팀이 직접 배포하고 결과를 확인할 수 있도록 공통 도구와 권한을 관리한다. | [세 분야의 조직과 운영 문화](../TEAMS.md) · [내부 개발자 플랫폼](12-platform-engineering/README.md) |
| 변경 관리 | 동료는 코드와 영향 범위를, 운영 승인자는 실행 계획과 복구 절차를 검토한다. 계획이 바뀌면 다시 승인받는다. 실행 기록과 서비스 검증 결과를 변경 번호로 연결한다. | [Terraform 변경관리](03-infrastructure-as-code/CHANGE-MANAGEMENT.md) · [실행 결과와 종결](03-infrastructure-as-code/CHANGE-MANAGEMENT.md#6-변경-번호-하나로-실행-결과를-검증하고-종결한다) |
| 점진 배포 | 새 버전에 일부 요청만 보낸다. 같은 종류의 요청끼리 오류율과 응답 시간을 비교하고, 두 버전이 함께 쓰는 자원의 부하도 확인한다. | [배포 범위와 중단 기준](METHODS.md) |
| 서비스 신뢰성 | 사용자가 얻은 결과를 기준으로 서비스 수준 목표를 정한다. 목표가 허용하는 실패량인 오류 예산이 얼마나 남았고 얼마나 빨리 줄어드는지 따로 확인한다. | [SRE와 오류 예산](11-sre/README.md) |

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

[처음부터 읽기](01-cloud-architecture/README.md) · [이 배포 방식을 모델에 적용하기](../03-ai-infra-agent-ops/09-model-serving/README.md)
