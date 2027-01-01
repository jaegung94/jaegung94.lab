[← Traditional Infra](../README.md) · [Lab](../../README.md)

# 데이터베이스의 읽기와 쓰기

조회 한 건은 금방 끝나는데 데이터를 수정할수록 같은 조회가 느려질 수 있다. 원인을 찾으려면 인덱스가 어느 행을 가리키는지와 그 행의 과거 버전을 언제 버릴 수 있는지를 함께 봐야 한다. PostgreSQL 16에서 일반 테이블과 B-tree 인덱스, 기본 격리 수준인 Read Committed를 기준으로 설명한다.

## 인덱스로 찾은 행을 바로 반환할 수 없는 이유

PostgreSQL은 수정할 때 새 행 버전을 만든다. [다중 버전 동시성 제어(MVCC)](https://www.postgresql.org/docs/16/mvcc-intro.html) 덕분에 다른 트랜잭션이 수정 중이어도 일반 조회는 자신에게 보이는 버전을 읽을 수 있다. 같은 행을 수정하려는 두 트랜잭션 사이에는 여전히 대기가 생길 수 있다.

[Read Committed](https://www.postgresql.org/docs/16/transaction-iso.html)에서는 일반 조회 문장마다 새 스냅샷을 얻는다. 한 트랜잭션 안에서도 두 번째 조회에는 그사이 커밋된 변경이 보일 수 있다. 여러 조회의 기준 시점을 맞추려면 Repeatable Read를 검토하되, 오래 유지되는 스냅샷이 예전 행 버전의 정리를 늦출 수 있다는 점도 고려한다.

인덱스가 후보의 위치를 찾아도 현재 스냅샷에 보이는지는 보통 테이블 페이지에서 확인한다. 필요한 열이 모두 인덱스에 있고 해당 페이지의 모든 행이 누구에게나 보인다고 가시성 맵에 표시됐다면 [이 접근을 생략할 수 있다](https://www.postgresql.org/docs/16/indexes-index-only-scans.html). 수정이 잦은 테이블에서는 인덱스에 열을 더 넣은 만큼 공간과 쓰기 비용을 지불해도 예상만큼 읽기를 줄이지 못할 수 있다.

## 쓰기 작업이 남기는 두 가지 비용

[WAL](https://www.postgresql.org/docs/16/wal-intro.html)은 바뀐 데이터 페이지를 영구 저장소에 반영하기 전에 변경 기록을 먼저 보존한다. 일반적인 로컬 동기 커밋은 커밋 기록까지의 WAL 저장을 기다린다. 장애 후에는 이미 저장한 데이터 페이지에 필요한 변경을 재적용할 수 있다. 쓰기 지연을 분석할 때 WAL 동기화와 데이터 페이지 쓰기를 나눠 보는 이유다.

한편 [VACUUM](https://www.postgresql.org/docs/16/routine-vacuuming.html)은 더 이상 보일 필요가 없는 행 버전의 공간을 재사용할 수 있게 한다. 일반 VACUUM 뒤에도 파일 크기는 그대로일 수 있다. 용량 계획에는 현재 행과 인덱스 외에 정리 대기 중인 버전, 보관 중인 WAL도 포함한다.

## 오래된 스냅샷의 흔적 읽기

[통계 뷰](https://www.postgresql.org/docs/16/monitoring-stats.html)에서 `n_dead_tup` 추정치와 `last_autovacuum`의 변화를 보고, `pg_stat_activity`의 `xact_start`와 `backend_xmin`을 비교한다. 접속 시간이 길다는 이유만으로 정리를 막는다고 단정할 수는 없다.

오래된 스냅샷을 보유한 작업의 종료 가능성을 담당자와 확인한다. 종료 후에는 정리가 따라잡는지, 같은 조건의 [실행 계획](https://www.postgresql.org/docs/16/using-explain.html)에서 테이블 접근이 줄었는지 확인한다. `EXPLAIN ANALYZE`는 실제 문장을 실행하므로 여기서는 이미 수집된 계획을 사용한다.

[다음 · 접근 제어와 권한 회수](../09-security/README.md)
