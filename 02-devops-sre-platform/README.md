[← Lab](../README.md) · [이전 분야 · Traditional Infra](../01-traditional-infra/README.md) · [다음 분야 · AI Infra · Agent Ops →](../03-ai-infra-agent-ops/README.md)

# DevOps · SRE · Platform

## DevOps · SRE · Platform 운영 방법론

| 구분 | 운영 방식 | 관련 문서 |
| --- | --- | --- |
| 운영 기준 | 서비스별로 지킬 목표와 책임자를 정한다. 설계 검토부터 변경, 장애 복구, 비용 검토, 폐기까지 같은 기준으로 판단한다. | [공통 운영 방법론](METHODS.md) · [세 분야의 조직과 운영 문화](../TEAMS.md) |
| 설계와 구현 | 플랫폼팀은 반복해서 쓸 구성과 권한을 제공한다. 서비스팀은 환경별 입력을 정하고 장애 시 남는 용량을 검증한다. | [Terraform 모듈 설계](03-infrastructure-as-code/MODULES.md) · [내부 개발자 플랫폼](12-platform-engineering/README.md) |
| 변경과 검증 | 동료는 코드와 영향 범위를, 운영 승인자는 실행 계획과 복구 절차를 검토한다. 계획이 달라지면 다시 승인하고 실행 증적과 서비스 결과를 연결한다. | [Terraform 변경관리](03-infrastructure-as-code/CHANGE-MANAGEMENT.md) · [실행 결과와 종결](03-infrastructure-as-code/CHANGE-MANAGEMENT.md#6-변경-번호-하나로-실행-결과를-검증하고-종결한다) |
| 운영과 개선 | 사용자 영향, 공유 자원의 여유, 비용을 함께 본다. 변경 중단과 당직 호출을 구분하고 점검에서 발견한 빈틈을 다음 설계에 반영한다. | [점진 배포 사례](METHODS.md#배포를-어디까지-허용하고-언제-멈출까) · [오류 예산](11-sre/README.md) · [비용 관리](14-finops/README.md) |

## 클라우드 인프라 설계와 구축

| 글 | 다루는 범위 | 운영 산출물 예시 |
| --- | --- | --- |
| [01 · 클라우드 아키텍처 설계와 운영](01-cloud-architecture/README.md) | 계정과 환경 분리, 확장·고가용성, 재해 복구 | 장애 범위와 복구 목표표 |
| [02 · 클라우드 네트워크 설계와 운영](02-aws/README.md) | 주소·DNS, 인입과 송신, 사내망 연결, 접근 제어 | 양방향 통신 경로표 |
| [03 · Infrastructure as Code 설계와 변경관리](03-infrastructure-as-code/README.md) | 모듈과 상태 분리, 계획 심사, 변경 이력과 복구 | 상태 소유자와 승인 기록 |
| [04 · 구성 관리와 인프라 자동화](04-configuration-management/README.md) | 대상 분류, 버전 고정, 순차 배포와 편차 관리 | 대상 명단과 배치별 검증표 |

## 컨테이너와 애플리케이션 플랫폼

| 글 | 다루는 범위 | 운영 산출물 예시 |
| --- | --- | --- |
| [05 · 컨테이너 아키텍처와 운영](05-containers/README.md) | 이미지와 실행 환경, 격리, 자원 한도와 저장소 | 컨테이너 실행 조건 |
| [06 · Kubernetes 아키텍처와 클러스터 운영](06-kubernetes/README.md) | 클러스터 경계, 배치, 증설·업그레이드와 복구 | 노드 교체 전 용량표 |
| [07 · CI/CD 아키텍처와 배포 전략](07-ci-cd/README.md) | 빌드와 검증, 환경별 승격, 점진 배포와 원복 | 배포 승인·중단 기준 |
| [08 · GitOps와 선언적 운영](08-gitops/README.md) | 저장소와 권한, 상태 조정, 긴급 변경 | 필드별 관리 주체와 복귀 절차 |
| [09 · 서비스 네트워킹과 트래픽 관리](09-networking/README.md) | 서비스 발견, 게이트웨이, 부하 분산과 연결 종료 | 호출 경로와 트래픽 정책 |

## 서비스 운영과 거버넌스

| 글 | 다루는 범위 | 운영 산출물 예시 |
| --- | --- | --- |
| [10 · Observability 아키텍처와 운영](10-observability/README.md) | 신호 설계, 수집·저장, 경보와 데이터 품질 | 관측 항목과 수집 경로 |
| [11 · SRE와 서비스 신뢰성 관리](11-sre/README.md) | 서비스 수준 목표, 오류 예산, 당직과 사후 개선 | 신뢰성 정책과 장애 기록 |
| [12 · Platform Engineering과 내부 개발자 플랫폼](12-platform-engineering/README.md) | 공통 배포 경로, 셀프서비스, 지원과 폐기 | 서비스 목록과 책임 경계 |
| [13 · 클라우드 보안과 DevSecOps](13-devsecops/README.md) | 계정·권한, 데이터 보호, 공급망과 감사 | 통제별 증적과 예외 만료일 |
| [14 · FinOps와 클라우드 비용 관리](14-finops/README.md) | 원가 배분, 예산과 예측, 사용량과 요금 최적화 | 비용 기준과 조치 결과표 |

## 실습

[모듈 설계](../labs/terraform/README.md)에서 정한 입력과 상태 경계를 [변경 심사](../labs/terraform/change-management/README.md)와 [배포 리허설](../labs/terraform/delivery/README.md)에서 대조한다. AWS 운영 실습은 [보안 아키텍처](../labs/aws-security-architecture.md), [관측성](../labs/aws-observability.md), [FinOps](../labs/aws-finops.md)로 나뉜다.

[처음부터 읽기](01-cloud-architecture/README.md) · [이 배포 방식을 모델에 적용하기](../03-ai-infra-agent-ops/09-model-serving/README.md)
