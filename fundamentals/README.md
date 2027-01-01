[← jaegung94.lab](../README.md)

# Fundamentals

시스템이 느려질 때 자원을 더 주면 해결되는 경우도 있고, 동시에 처리하는 일을 줄여야 회복되는 경우도 있습니다. 두 상황을 구별하려면 각 계층이 무엇을 보장하고 무엇을 기다리는지 알아야 합니다. 아래 열 개 장은 각각 독립적으로 읽을 수 있습니다.

| 분야 | 핵심 원리와 설계 판단 | 설명 기준 |
| --- | --- | --- |
| [01 자료구조와 동시 실행](01-code/README.md) | 연산 비용, 메모리, 병렬성, 대기열과 취소 | CPython 3.12 |
| [02 네트워크와 HTTP](02-network/README.md) | 이름 해석, 전송 순서, 연결 재사용, 시간 제한 | TCP, TLS 1.3, HTTP/1.1~3 |
| [03 Linux 자원 관리](03-linux/README.md) | CPU 할당량, 페이지 회수, I/O, 자원 압력 | Linux 6.12, cgroup v2 |
| [04 인증과 권한 경계](04-security/README.md) | 신원 확인, 객체별 인가, 권한 회수와 감사 | NIST SP 800-207, RFC 8725·9700 |
| [05 데이터베이스와 동시성](05-database/README.md) | MVCC, 인덱스, 잠금, WAL, 시점 복구 | PostgreSQL 16 |
| [06 분산 시스템과 전달 보장](06-distributed-systems/README.md) | 합의, 정족수, 중복과 순서, 재처리 | Raft, Apache Kafka 3.8 |
| [07 변경 관리와 배포](07-delivery/README.md) | 버전 식별, 산출물 출처, 점진 배포와 호환성 | Git 2.50, SLSA 1.0 |
| [08 컨테이너와 오케스트레이션](08-containers/README.md) | 자원 배치, 상태 수렴, 준비 검사와 종료 | Kubernetes core/v1, apps/v1, policy/v1 |
| [09 관측과 통계 해석](09-observability/README.md) | 측정 경계, 분포, 표본 편향, 오류 예산 | Prometheus 3.x의 고전 히스토그램, W3C Trace Context |
| [10 용량 설계와 재해 복구](10-system-design/README.md) | 병목, 과부하 제어, 장애 영역, 복원 검증 | 정상 상태의 대기행렬 모델, Google SRE, AWS Well-Architected |

## 증상에서 출발하기

- **CPU가 낮은데 응답이 늦다.** [프로세스 내부 대기](01-code/README.md)와 [커널 자원 압력](03-linux/README.md)을 구분한 뒤 [DB 잠금과 풀](05-database/README.md)을 확인합니다.
- **호출이 끝났는지 알 수 없다.** [네트워크의 시간 제한](02-network/README.md)과 [재처리의 중복 방지](06-distributed-systems/README.md)를 연결해 읽습니다.
- **배포 때만 오류가 난다.** [버전 호환성](07-delivery/README.md), [트래픽 전환](08-containers/README.md), [측정 구간](09-observability/README.md) 순으로 원인을 좁힙니다.

각 장의 본문은 설명에 사용한 버전과 근거를 표시합니다. 등록된 표준이 명시하는 보장과 특정 구현의 동작을 구분하고, 운영 자료의 수치는 원래의 부하와 장애 조건을 확인한 뒤 적용하세요. 이 버전은 해당 기술의 최신판이나 권장 배포 버전을 의미하지 않습니다. 계산은 명시한 가정을 대입한 결과이며 부하 시험 수치와 구분합니다. `practice.md`에는 기존 응용 사례와 실습을 모았습니다. 하위 기술 자료는 작성 시점과 구현이 다를 수 있으므로 해당 설정과 릴리스 문서를 함께 확인하세요.
