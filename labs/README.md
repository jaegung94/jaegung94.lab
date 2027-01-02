[Lab 홈](../README.md)

# 실습실

여기서는 직접 조건을 바꾸고 결과를 비교한다. 처음 읽는다면 관심 있는 문제에서 **먼저 결정을 적은 뒤** 풀이를 연다. 아래의 입력과 사건은 모두 가상이다. 계정에 접속하거나 운영 환경을 변경할 필요가 없다.

## 기록을 읽고 운영 결정 내리기

| 실습 | 입력 | 연습할 결정 | 막힐 때 읽을 방법론 |
| --- | --- | --- | --- |
| [01 · 점검 승인](01-maintenance/README.md) | [호스트 배치](01-maintenance/hosts.csv) | 한 호스트를 비운 뒤 전원 계통까지 잃어도 되는가 | [장애 범위와 복구](../01-traditional-infra/METHODS.md) |
| [02 · 카나리 확대](02-canary/README.md) | [버전별 요청](02-canary/requests.csv) | 전체 성공률이 좋아졌는데 확대를 멈춰야 할까 | [변경과 배포](../02-devops-sre-platform/METHODS.md) |
| [03 · 학습 병목](03-training/README.md) | [스텝 시간표](03-training/overlap.csv) | 통신 속도를 높이면 어느 구간이 실제로 줄어드는가 | [GPU 용량과 작업 시간](../03-ai-infra-agent-ops/METHODS.md) |
| [04 · 운영 봇 검토](04-ops-review/README.md) | [사건 시각과 권한](04-ops-review/events.csv) | 최신 문장을 게시할 수 있는 근거가 남아 있는가 | [AI를 활용한 운영](../03-ai-infra-agent-ops/15-ai-for-operations/README.md) |

CSV는 GitHub에서 표로 읽거나 스프레드시트로 열 수 있다. 앞의 세 실습은 기본 문제와 조건을 바꾼 추가 문제로 구성된다. CSV는 추가 문제의 입력이다. 네 번째 실습은 행이 도착한 순서대로 판단한다.

## 코드로 변경 조건 검증하기

[Terraform 실습 안내](terraform/README.md)에서 실행 범위와 출력 해석을 먼저 읽는다. 처음에는 [서브넷 주소 계산](terraform/modules/subnet-plan/README.md)만 보고, 이후 [AWS 경로와 읽기 정책](terraform/modules/aws-private-paths/README.md), [여러 영역을 조합한 예제](terraform/examples/private-egress/README.md)로 넘어간다. AWS 모의 시험에는 공급자 스키마가 필요하다.

## 운영팀의 변경 심사 맡기

[세 번째 서브넷 추가 요청](terraform/change-management/README.md)을 맡아 PR의 입력과 운영 계획을 대조한다. [변경 기록 양식](terraform/change-management/CHANGE.md)에 코드 검토자와 실행 승인자를 구분해 적고, 긴급 변경과 부분 실패가 발생한 시점에 다음 행동을 결정한다.

## 기업별 Terraform 운영 방식을 비교하고 주문 큐 심사하기

[13개 기업의 공개 사례](terraform/enterprise/CASES.md)에서 계정 발급, 모듈 버전 관리, 배포 승인과 사용처 추적을 비교한다. [AWS 계정과 모듈 설계](terraform/enterprise/ARCHITECTURE.md)를 참고해 어느 팀이 무엇을 맡을지 정한다.

[주문 큐 보관 기간 변경](terraform/enterprise/README.md)에서는 수정 1건, 삭제 0건인 계획을 [주문 5건](terraform/enterprise/evidence/orders.csv)과 대조한다. 운영에 반영할지 [검토 기록](terraform/enterprise/CHANGE.md)에 먼저 적은 뒤 판단 근거를 확인한다.

## 배포 자동화 연습하기

[AWS 배포 리허설](terraform/delivery/README.md)을 실행해 바뀐 계획이나 만료된 승인이 차단되는지 본다. [당직자 런북](terraform/delivery/RUNBOOK.md)에서 승인 후의 자동 확인과 일부 실패 시 인계 절차를 연습한다. 실제 배포는 전용 환경을 별도로 구성해야 한다.

## 결과를 남길 때

| 기록할 내용 | 점검 실습에서의 예 |
| --- | --- |
| 판단이 유효한 조건 | 피크 요청량, 점검 중인 호스트, 추가로 잃을 수 있는 장비 |
| 판단에 쓴 증거 | 살아남는 호스트별 처리량과 서로 통신할 수 있는 투표 멤버 수 |
| 조건을 바꾼 결과 | 단일 호스트 장애를 공용 전원 장애로 바꿨을 때 달라진 값 |
| 중단 또는 복귀 기준 | 처리량·정족수 중 하나라도 미달하면 중단하고 기존 배치의 동기화 상태 재확인 |
| 아직 알 수 없는 것 | 상위 전원과 공유 저장소까지 독립적인지는 별도 자료 필요 |

## AWS 비용과 예산 검토하기

[AWS FinOps 실습](aws-finops.md)에서 주문당 비용이 내려갔는데도 조직 지출이 늘어난 이유를 찾는다. 태그와 로그 수집량으로 비용을 배분하고 행사 일정을 반영해 월말 금액을 예측한다. 개발 환경의 사용 시간과 장기 약정 조건을 바꿔 절감액을 비교하고 다음 검토의 담당자와 기준을 정한다.

## AWS 보안 아키텍처 설계하기

[AWS 보안 아키텍처 설계 실습](aws-security-architecture.md)에서 주문 API의 계정별 역할과 네트워크 경계를 그린다. 새 작업이 시작되는 경로와 고객 요청 경로를 나눠 검토하고, 감사 기록과 연결 시험 결과로 배포를 보류하거나 재개할 조건을 정한다.

## AWS 옵저버빌리티 설계하기

[AWS 옵저버빌리티 설계 실습](aws-observability.md)에서 가상 주문 API의 SLI·SLO와 오류 예산을 계산하고, 신호 수집·대시보드·알림·조사 경로를 설계한다. 선택적으로 별도 테스트 계정의 기존 신호와 설계를 비교한다.
