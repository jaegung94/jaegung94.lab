[← jaegung94.lab](../../README.md)

# <img src="../../.github/images/projects.svg" width="44" alt="">Projects

쇼핑몰 주문 서비스를 배경으로 한 **가상 실습 시나리오**입니다. 인프라를 어떤 순서로 바꾸고, 어떤 신호가 보이면 멈추거나 되돌릴지 결정합니다.

## 프로젝트 목차

| 프로젝트 | 실습에서 판단할 문제 | 남길 기록 |
| --- | --- | --- |
| [온프레미스 → 클라우드 대규모 마이그레이션](scenarios/cloud-migration.md) | 새 DB에 주문이 들어온 뒤에도 기존 환경으로 돌아갈 수 있을까? | 이전 순서와 시점별 복구 계획 |
| [다수 서버의 OS 업그레이드](scenarios/os-upgrade.md) | 주문 조회는 되는데 알림이 멈췄다면 다음 서버도 교체할까? | 기존 서버와 교체 서버의 대응표 |
| [Nginx 대량 업그레이드](scenarios/nginx-upgrade.md) | 설정 검사를 통과했는데 앱에 전달된 주문 경로가 달라진 이유는? | 요청 경로 비교표와 복원할 버전 |
| [Linux 커널 대량 업그레이드](scenarios/kernel-upgrade.md) | 새 커널로 부팅했는데 명세서 파일이 보이지 않는다면? | 서버별 부팅 이력과 복귀 판정 |

## 실습 방법

각 프로젝트는 서버나 클라우드 계정 없이 독립적으로 연습할 수 있습니다. 문서 끝의 **판단 연습**에서 먼저 결정을 내리고 해설을 펼쳐 근거를 비교하세요.

1. **범위 확정** · 대상과 제외 대상을 구분하고, 변경 전 정상 응답과 복구에 필요한 자료를 기록합니다.
2. **진행 여부 결정** · 대표 대상부터 시험합니다. 다음 묶음을 시작하기 전에 남은 처리 여력과 시험 주문의 처리 결과를 확인합니다. 근거가 부족하면 보류합니다.
3. **작업 기록** · [운영 절차 양식](../../shared/templates/runbook.md)에 적용 완료, 롤백, 격리, 미착수 대상을 구분해 적습니다. 복구 후에는 같은 요청으로 다시 검증합니다.

<details>
<summary>기존 예제와 실행 방법 · 주문 API, 시세 알림, 입금 감지</summary>

**[쇼핑몰 주문 API의 AWS 네트워크](cloud-portfolio/README.md)**<br>
외부 요청은 받되 주문 DB에는 앱만 연결하도록 설계합니다.

**[시세 수집과 가격 알림](claude-driven-platform/README.md#가격-한-건-따라가기)**<br>
Go가 저장한 가격을 Python이 읽고 알림 조건과 비교합니다.

**[ETH와 ERC-20 토큰 입금 감지](crypto-domain/docs/exchange-ops/deposit-detection.md)**<br>
직접 전송과 토큰 전송에서 수신 주소를 어디서 확인하는지 비교합니다.

- **AWS** · [아키텍처 구축](cloud-portfolio/BUILD.md) · [Terraform 모듈](cloud-portfolio/terraform/modules/)
- **시세 알림** · [프로젝트 개요](claude-driven-platform/README.md) · [로컬 실행](claude-driven-platform/README.md#로컬에서-확인하기) · [알림 평가 코드](claude-driven-platform/apps/crypto-alert-service/app/services/alert_evaluator.py) · [설계 결정](claude-driven-platform/docs/decisions/INDEX.md)
- **블록체인** · [노드 운영](crypto-domain/README.md) · [모니터링](crypto-domain/docs/monitoring/prometheus-setup.md) · [수집기 예제](crypto-domain/examples/deposit_monitor.py)

[프로젝트별 원본과 변경 내역](../../SOURCES.md#프로젝트-자료)

</details>
