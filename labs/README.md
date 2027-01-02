[Lab 홈](../README.md)

# 실습실

Terraform으로 변경 조건을 검토하고 AWS 비용·보안·관측성 운영을 연습한다. 기본 실습은 가상 자료로 진행한다. 별도 계정이 필요한 단계는 각 실습에서 범위와 전제 조건을 확인한다.

## 코드로 변경 조건 검증하기

[AWS Terraform 모듈 설계 실습](terraform/README.md)에서 디렉터리 구조, 변수 명세, 환경별 상태 관리표와 CI/CD 승인 절차를 작성한다. [서브넷 주소 계산](terraform/modules/subnet-plan/README.md)과 [AWS 경로와 읽기 정책](terraform/modules/aws-private-paths/README.md)을 [루트 구성](terraform/examples/private-egress/README.md)에서 연결하고, 기존 대역을 바꾸는 제안이 어느 단계에서 거절되는지 확인한다.

## 운영팀의 변경 심사 맡기

[세 번째 서브넷 추가 요청](terraform/change-management/README.md)을 맡아 PR의 입력과 운영 계획을 대조한다. [변경 기록 양식](terraform/change-management/CHANGE.md)에 코드 검토자와 실행 승인자를 구분해 적고, 긴급 변경과 부분 실패가 발생한 시점에 다음 행동을 결정한다.

## 기업별 Terraform 운영 방식을 비교하고 주문 큐 심사하기

[13개 기업의 공개 사례](terraform/enterprise/CASES.md)에서 계정 발급, 모듈 버전 관리, 배포 승인과 사용처 추적을 비교한다. [AWS 계정과 모듈 설계](terraform/enterprise/ARCHITECTURE.md)를 참고해 어느 팀이 무엇을 맡을지 정한다.

[주문 큐 보관 기간 변경](terraform/enterprise/README.md)에서는 수정 1건, 삭제 0건인 계획을 [주문 5건](terraform/enterprise/evidence/orders.csv)과 대조한다. 운영에 반영할지 [검토 기록](terraform/enterprise/CHANGE.md)에 먼저 적은 뒤 판단 근거를 확인한다.

## 배포 자동화 연습하기

[AWS 배포 리허설](terraform/delivery/README.md)을 실행해 바뀐 계획이나 만료된 승인이 차단되는지 본다. [당직자 런북](terraform/delivery/RUNBOOK.md)에서 승인 후의 자동 확인과 일부 실패 시 인계 절차를 연습한다. 실제 배포는 전용 환경을 별도로 구성해야 한다.

## AWS 비용과 예산 검토하기

[AWS FinOps 실습](aws-finops.md)에서 태그로 개발·스테이징 EC2를 구분하고 퇴근 후 중지와 출근 전 시작을 예약하는 절차를 익힌다. 서버 상태와 업무 복귀를 확인한 뒤 인스턴스 크기, 미사용 볼륨·IP, S3 보관 주기, 예산·비용 이상 알림과 약정을 검토한다.

## AWS 보안 아키텍처 설계하기

[AWS 보안 아키텍처 설계 실습](aws-security-architecture.md)에서 주문 API의 계정별 역할과 네트워크 경계를 그린다. 새 작업이 시작되는 경로와 고객 요청 경로를 나눠 검토하고, 감사 기록과 연결 시험 결과로 배포를 보류하거나 재개할 조건을 정한다.

## AWS 옵저버빌리티 설계하기

[AWS 옵저버빌리티 설계 실습](aws-observability.md)에서 가상 주문 API의 SLI·SLO와 오류 예산을 계산하고, 신호 수집·대시보드·알림·조사 경로를 설계한다. 선택적으로 별도 테스트 계정의 기존 신호와 설계를 비교한다.

[학습 기록 · AI로 기술 문서를 개편할 때 기존 사례가 반복된 이유](ai-document-review.md)
