[jaegung94.lab](../../README.md)

# Projects

## [AWS 네트워크와 Private EKS](cloud-portfolio/README.md)

서비스와 환경별로 VPC를 분리하고 서브넷을 할당하는 설계입니다. 운영 환경에 배포하기 전, 모듈의 계산 결과를 주소 설계표와 비교합니다.

[전체 구성도](cloud-portfolio/terraform/diagrams/aws-infrastructure-diagram.md) · [서브넷 설계표](cloud-portfolio/docs/service-network-architecture.md#commerce-prod-example) · [Terraform 모듈](cloud-portfolio/terraform/modules/service-vpc/main.tf) · [PDF](cloud-portfolio/enterprise-cloud-portfolio.pdf)

## [시세 API와 알림 서비스](claude-driven-platform/README.md)

Go API가 저장한 가격을 Python 서비스가 읽고 알림 조건과 비교합니다. 조건 충족 횟수와 실제 발송 성공 여부를 구분하려면 평가 로직과 전송 로그를 함께 확인합니다.

[로컬 실행](claude-driven-platform/README.md#로컬에서-확인하기) · [알림 평가 코드](claude-driven-platform/apps/crypto-alert-service/app/services/alert_evaluator.py) · [설계 결정](claude-driven-platform/docs/decisions/INDEX.md)

## [블록체인 노드와 입금 감지](crypto-domain/README.md)

노드 동기화 지연과 수집기 누락을 구분합니다. 직접 전송과 토큰 전송에서 수신 주소가 기록되는 위치를 비교합니다.

[노드 모니터링](crypto-domain/docs/monitoring/prometheus-setup.md) · [입금 처리 절차](crypto-domain/docs/exchange-ops/deposit-detection.md) · [수집기 예제](crypto-domain/examples/deposit_monitor.py)

---

[프로젝트별 원본과 변경 내역](../../SOURCES.md#프로젝트-자료)
