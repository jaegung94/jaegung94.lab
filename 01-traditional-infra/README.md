[← Lab](../README.md) · [다음 분야 · DevOps & Platform →](../02-devops-platform/README.md)

# Traditional Infra

새벽에 서버 한 대를 꺼도 될까? 평소에 서로 대신 일하던 두 서버가 같은 스위치에 물려 있다면, 그 스위치를 내리는 날에는 둘 다 멈춘다. 이 분야에서는 요청 한 건이 어느 장비를 지나 어디에 기록되는지 따라간다. 각 글의 상황과 수치는 설명을 위한 가상 예시다.

먼저 장비를 쌓아 두는 선반인 랙을 그린다. 전원과 케이블, 디스크를 그린 뒤 그 위에 운영체제와 가상 머신(VM)을 올려 보자. 서로 다른 주소로 접속하던 서비스가 같은 장비를 쓰는 곳이 보인다.

## 물리 환경의 운영 방법론

[서버 한 대를 안전하게 비우는 방법](METHODS.md)에서 장비 하나를 지워 보고도 일이 계속되는지 확인한다. 남은 서버가 요청을 모두 처리할 수 있어도 데이터 변경에 필요한 표가 부족할 수 있다.

[세 분야의 조직과 운영 문화](../TEAMS.md)에서는 DBA(데이터베이스 관리자)와 네트워크·서버 엔지니어가 같은 검색 장애를 두고 어떤 기록을 맞춰 보는지 따라간다.

## 서버가 일을 처리하는 과정

| 글 | 핵심 질문 |
| --- | --- |
| [01 · 컴퓨터 구조와 메모리 계층](01-computer-architecture/README.md) | 코어를 늘려도 처리량이 멈추는 이유는 무엇일까? |
| [02 · 운영체제의 실행과 대기](02-operating-system/README.md) | 작업이 CPU를 기다리는 시간과 입출력을 기다리는 시간을 어떻게 가를까? |
| [03 · Linux 서비스 운영](03-linux/README.md) | 호스트에는 자원이 남는데 서비스만 멈춘다면 무엇을 볼까? |
| [04 · 네트워크와 전송 성능](04-network/README.md) | 대역폭과 왕복 시간이 전송량에 어떤 제약을 줄까? |
| [05 · 스토리지와 데이터 내구성](05-storage/README.md) | 쓰기 완료 응답을 받은 데이터는 어디까지 저장됐을까? |
| [06 · 가상화와 자원 배치](06-virtualization/README.md) | 가상 머신이 같은 호스트에서 경쟁하는 자원은 무엇일까? |

## 요청이 데이터로 남기까지

| 글 | 핵심 질문 |
| --- | --- |
| [07 · 웹 서버와 애플리케이션 서버](07-web-was/README.md) | 요청이 어느 대기열에서 밀리기 시작했을까? |
| [08 · 데이터베이스의 읽기와 쓰기](08-database/README.md) | 조회와 갱신이 겹칠 때 어떤 비용이 생길까? |
| [09 · 접근 제어와 권한 회수](09-security/README.md) | 접근을 허용하거나 회수한 결과를 어디서 확인할까? |

## 장애에 대비하고 복구하기

| 글 | 핵심 질문 |
| --- | --- |
| [10 · 고가용성과 쓰기 권한 전환](10-high-availability/README.md) | 이전 주 서버가 계속 쓰는 상황을 어떻게 막을까? |
| [11 · 백업과 재해 복구](11-backup-dr/README.md) | 복원 가능한 마지막 시각과 서비스 재개 시각을 어떻게 구할까? |
| [12 · 서버 점검과 서비스 복귀](12-operations/README.md) | 한 번에 몇 대까지 재부팅할 수 있을까? |

## 장비 증상에서 다음 조사로

- **한 랙만 느리다** → [열 상태](01-computer-architecture/README.md) · [스위치](04-network/README.md) · [VM 배치](06-virtualization/README.md) · [GPU 서버의 카드 연결](../03-ai-infrastructure/03-gpu-server/README.md)
- **쓰기가 밀린다** → [장치 응답](05-storage/README.md)과 [DB 기록 대기](08-database/README.md)를 구분한다. [서버 전환](10-high-availability/README.md)과 [과거로 복원](11-backup-dr/README.md)의 목적도 다르다.
- **점검을 자동화한다** → [복귀 기준](12-operations/README.md)을 [Ansible 중단 조건](../02-devops-platform/04-configuration-management/README.md)으로 옮긴다.

## 운영 연습

[점검 승인 실습으로 이동](../labs/01-maintenance/README.md) · 한 호스트를 비운 뒤 추가 장애가 생기면 웹 처리량과 정족수가 어떻게 달라지는지 계산한다.

[처음부터 읽기](01-computer-architecture/README.md) · [클라우드에서 장애 영역 나누기](../02-devops-platform/01-cloud-architecture/README.md)
