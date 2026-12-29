[jaegung94.lab](../../README.md) / [Infrastructure](../infrastructure/README.md)

# 데이터와 메시징

| 용도 | 구성 요소 | 실습 |
| --- | --- | --- |
| 상태 저장 | [etcd](etcd-practice/README.md) | [스냅샷 백업과 복원](etcd-practice/docs/04-backup-restore/backup-guide.md) |
| 캐시 | [Redis](redis-practice/README.md) | [조회 방식에 따른 자료형 선택](redis-practice/docs/02-data-structures/data-type-selection.md) |
| 메시지 처리 | [Kafka](kafka-practice/README.md) | [소비자 그룹의 파티션 할당](kafka-practice/docs/01-core-concepts/consumer-group.md) |
| 검색 | [Elasticsearch](elasticsearch-practice/README.md) | [문서 구조와 검색 조건에 맞춘 색인 설계](elasticsearch-practice/docs/01-core-concepts/index-design.md) |

## 메시지 처리 지연

한 소비자 그룹에서 파티션 하나는 한 번에 한 소비자가 읽습니다. 소비자를 파티션 수보다 많이 늘리면 할당받을 파티션이 없는 소비자가 생깁니다.

[KEDA 설정](../containers/keda-practice/docs/03-scalers/kafka-scaler.md)과 [확장 실습](../containers/keda-practice/docs/04-tutorials/hands-on.md)에서 지연이 늘어날 때 실제로 메시지를 처리하는 소비자 수를 확인합니다.
