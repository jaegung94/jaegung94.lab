[jaegung94.lab](../../README.md) / [주제별 서가](../../README.md#주제별-서가)

# 데이터와 메시징

클러스터 상태를 보관하는 etcd, 빠른 조회를 위한 Redis, 이벤트를 전하는 Kafka, 문서를 검색하는 Elasticsearch를 다룹니다.

| 실습 안내서 | 궁금한 내용부터 읽기 |
| --- | --- |
| **[etcd](etcd-practice/README.md)** | [클러스터를 복구하려면 무엇을 백업해야 할까?](etcd-practice/docs/04-backup-restore/backup-guide.md) |
| **[Redis](redis-practice/README.md)** | [순위표와 중복 없는 목록에는 어떤 자료형이 맞을까?](redis-practice/docs/02-data-structures/data-type-selection.md) |
| **[Apache Kafka](kafka-practice/README.md)** | [소비자를 늘리면 파티션은 어떻게 나뉠까?](kafka-practice/docs/01-core-concepts/consumer-group.md) |
| **[Elasticsearch](elasticsearch-practice/README.md)** | [검색할 문서를 어떤 기준으로 색인할까?](elasticsearch-practice/docs/01-core-concepts/index-design.md) |

## 이어서 해 볼 실험

[Kafka 소비자 그룹](kafka-practice/docs/01-core-concepts/consumer-group.md)에서 파티션과 소비자의 관계를 확인한 다음 [KEDA의 Kafka 스케일러](../containers/keda-practice/docs/03-scalers/kafka-scaler.md)에서 처리 지연을 줄이는 방법을 살펴보세요.

<details>
<summary>문서 목차와 실습 파일 모아 보기</summary>

**etcd** · [문서](etcd-practice/docs/README.md) · [실습 파일](etcd-practice/ops/README.md) · [원본 가이드](etcd-practice/assistant-guide.md)<br>
쿼럼, 클러스터 구성과 백업 복원

**Redis** · [문서](redis-practice/docs/README.md) · [실습 파일](redis-practice/ops/README.md) · [원본 가이드](redis-practice/assistant-guide.md)<br>
자료구조, 캐시, Sentinel과 클러스터

**Apache Kafka** · [문서](kafka-practice/docs/README.md) · [실습 파일](kafka-practice/ops/README.md) · [원본 가이드](kafka-practice/assistant-guide.md)<br>
Strimzi 기반 스트리밍과 운영

**Elasticsearch** · [문서](elasticsearch-practice/docs/README.md) · [실습 파일](elasticsearch-practice/ops/README.md) · [원본 가이드](elasticsearch-practice/assistant-guide.md)<br>
ECK 기반 검색 클러스터와 인덱스 운영

</details>

[첫 실험 노트](../README.md) · [원본 커밋](../../SOURCES.md)
