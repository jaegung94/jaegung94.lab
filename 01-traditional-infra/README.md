[← Lab](../README.md) · [다음 분야 · DevOps & Platform →](../02-devops-platform/README.md)

# Traditional Infra

한 대의 서버가 요청을 처리하는 과정부터 여러 대가 같은 데이터를 지키는 방식까지 살펴본다. 장애를 조사할 때는 증상이 보이는 계층에서 시작해 바로 아래의 자원을 확인해 보자.

출발점은 **물리 서버와 랙**이다. CPU 소켓과 메모리 채널, NIC와 스위치, 디스크와 컨트롤러, 전원 계통을 그린 다음 그 위에서 실행되는 운영체제와 서비스를 겹쳐 본다. 서로 다른 VM이나 IP 주소가 같은 물리 장치에 모이는 곳이 점검 범위를 결정한다.

## 물리 환경의 운영 방법론

[서버 한 대를 안전하게 비우는 방법](METHODS.md)에서 시작한다. 요청·기록·관리 경로가 함께 지나는 물리 장치를 찾고 장애가 겹칠 때 남는 용량과 투표 수를 계산한다. 장치가 느려지는 원인을 좁힌 다음에는 복귀와 데이터 대사에 필요한 시간을 점검 창에서 먼저 뺀다.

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

- **한 랙에서만 응답이 늦다.** [소켓별 메모리와 열 상태](01-computer-architecture/README.md), [스위치와 전송 경로](04-network/README.md), [가상 머신 배치](06-virtualization/README.md)를 같은 장비 목록에 대조한다. GPU 서버라면 [가속기와 NIC 연결](../03-ai-infrastructure/03-gpu-server/README.md)까지 본다.
- **디스크 교체 뒤에도 쓰기가 밀린다.** [저장 장치의 완료 조건](05-storage/README.md)과 [DB의 WAL 대기](08-database/README.md)를 구분한 뒤 [복제본 전환](10-high-availability/README.md)과 [과거 시점 복구](11-backup-dr/README.md) 중 어떤 목적이 필요한지 판단한다.
- **점검 순서를 자동화하려 한다.** [서비스 복귀 기준](12-operations/README.md)을 먼저 정하고 [Ansible 변경 절차](../02-devops-platform/04-configuration-management/README.md)에 다음 장비로 넘어가지 않을 조건을 옮긴다.

## 운영 연습

[점검 승인 실습으로 이동](../labs/01-maintenance/README.md) · 한 호스트를 비운 뒤 추가 장애가 생기면 웹 처리량과 정족수가 어떻게 달라지는지 계산한다.

[처음부터 읽기](01-computer-architecture/README.md) · [클라우드에서 장애 영역 나누기](../02-devops-platform/01-cloud-architecture/README.md)
