[← Lab](../README.md) · [다음 분야 · DevOps · SRE · Platform →](../02-devops-sre-platform/README.md)

# Traditional Infra

## 전통적 인프라의 운영 방법론

| 구분 | 운영 방식 | 관련 문서 |
| --- | --- | --- |
| 장비 점검 | 전원·네트워크·스토리지를 공유하는 범위를 파악한다. 남은 서버의 처리 용량을 계산한다. 투표로 변경을 확정하는 시스템은 필요한 표 수도 확인한다. | [서버 한 대를 안전하게 비우는 방법](METHODS.md) |
| 조직과 역할 | 서버 엔지니어는 장비와 운영체제, 네트워크 엔지니어는 연결 경로, 데이터베이스 관리자(DBA)는 데이터 보호와 복구를 맡는다. | [세 분야의 조직과 운영 문화](../TEAMS.md) |
| 협업과 운영 문화 | 담당자들이 작업의 영향을 함께 검토한다. 불확실한 점도 공유하고, 중단을 결정할 사람과 다음 근무자에게 넘길 내용을 정한다. | [역할 분담과 인계](../TEAMS.md#우리-조직에서는-누가-이-일을-맡을까) |
| 변경 관리 | 원상 복구와 서비스 확인에 필요한 시간을 먼저 확보한다. 첫 장비의 응답 시간과 오류율을 확인한 뒤 다음 장비를 점검한다. | [서버 점검과 서비스 복귀](12-operations/README.md) |
| 장애 복구 | 장비 장애에는 대기 서버 전환을, 데이터 손상에는 정상 시점으로의 복원을 검토한다. 복구 후 실제 업무 처리를 확인한다. | [서버 전환](10-high-availability/README.md) · [백업과 재해 복구](11-backup-dr/README.md) |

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

- **한 랙만 느리다** → [열 상태](01-computer-architecture/README.md) · [스위치](04-network/README.md) · [VM 배치](06-virtualization/README.md) · [GPU 서버의 카드 연결](../03-ai-infra-agent-ops/03-gpu-server/README.md)
- **쓰기가 밀린다** → [장치 응답](05-storage/README.md)과 [DB 기록 대기](08-database/README.md)를 구분한다. [서버 전환](10-high-availability/README.md)과 [과거로 복원](11-backup-dr/README.md)의 목적도 다르다.
- **점검을 자동화한다** → [복귀 기준](12-operations/README.md)을 [Ansible 중단 조건](../02-devops-sre-platform/04-configuration-management/README.md)으로 옮긴다.

## 운영 연습

[점검 승인 실습으로 이동](../labs/01-maintenance/README.md) · 한 호스트를 비운 뒤 추가 장애가 생기면 웹 처리량과 정족수가 어떻게 달라지는지 계산한다.

[처음부터 읽기](01-computer-architecture/README.md) · [클라우드에서 장애 영역 나누기](../02-devops-sre-platform/01-cloud-architecture/README.md)
