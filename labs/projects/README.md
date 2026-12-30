[jaegung94.lab](../../README.md)

# Projects

## AWS × Terraform

[아키텍처 설계](cloud-portfolio/README.md) · [아키텍처 구축](cloud-portfolio/BUILD.md)

쇼핑몰 개발 환경의 VPC부터 DB 서브넷 그룹까지 10단계로 구축합니다.

## [시세 API와 알림 서비스](claude-driven-platform/README.md)

Go API가 저장한 가격을 Python 서비스가 읽고 알림 조건과 비교합니다. 조건 충족 횟수와 실제 발송 성공 여부를 구분하려면 평가 로직과 전송 로그를 함께 확인합니다.

[로컬 실행](claude-driven-platform/README.md#로컬에서-확인하기) · [알림 평가 코드](claude-driven-platform/apps/crypto-alert-service/app/services/alert_evaluator.py) · [설계 결정](claude-driven-platform/docs/decisions/INDEX.md)

## [블록체인 노드와 입금 감지](crypto-domain/README.md)

노드 동기화 지연과 수집기 누락을 구분합니다. 직접 전송과 토큰 전송에서 수신 주소가 기록되는 위치를 비교합니다.

[노드 모니터링](crypto-domain/docs/monitoring/prometheus-setup.md) · [입금 처리 절차](crypto-domain/docs/exchange-ops/deposit-detection.md) · [수집기 예제](crypto-domain/examples/deposit_monitor.py)

---

[프로젝트별 원본과 변경 내역](../../SOURCES.md#프로젝트-자료)
