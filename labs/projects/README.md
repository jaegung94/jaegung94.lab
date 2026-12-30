[← jaegung94.lab](../../README.md)

# <img src="../../.github/images/projects.svg" width="44" alt="">Projects

**[쇼핑몰 주문 API의 AWS 네트워크](cloud-portfolio/README.md)**<br>
외부 요청은 받되 주문 DB에는 앱만 연결하도록 설계합니다.

**[시세 수집과 가격 알림](claude-driven-platform/README.md#가격-한-건-따라가기)**<br>
Go가 저장한 가격을 Python이 읽고 알림 조건과 비교합니다.

**[ETH와 ERC-20 토큰 입금 감지](crypto-domain/docs/exchange-ops/deposit-detection.md)**<br>
직접 전송과 토큰 전송에서 수신 주소를 어디서 확인하는지 비교합니다.

<details>
<summary>실행 방법과 소스 코드</summary>

- **AWS** · [아키텍처 구축](cloud-portfolio/BUILD.md) · [Terraform 모듈](cloud-portfolio/terraform/modules/)
- **시세 알림** · [프로젝트 개요](claude-driven-platform/README.md) · [로컬 실행](claude-driven-platform/README.md#로컬에서-확인하기) · [알림 평가 코드](claude-driven-platform/apps/crypto-alert-service/app/services/alert_evaluator.py) · [설계 결정](claude-driven-platform/docs/decisions/INDEX.md)
- **블록체인** · [노드 운영](crypto-domain/README.md) · [모니터링](crypto-domain/docs/monitoring/prometheus-setup.md) · [수집기 예제](crypto-domain/examples/deposit_monitor.py)

[프로젝트별 원본과 변경 내역](../../SOURCES.md#프로젝트-자료)

</details>
