[jaegung94.lab](../../../README.md) / [데이터와 메시징](../README.md)

# Apache Kafka

> **첫 질문**　[소비자를 늘리면 파티션은 어떻게 나뉠까?](docs/01-core-concepts/consumer-group.md)

EKS와 Strimzi Operator 기준으로 Apache Kafka를 운영하기 위한 개인 학습 공간입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [첫 문서](docs/01-core-concepts/kafka-architecture.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | Kafka 개념, Producer/Consumer, 운영, 보안, 관측 문서 |
| [docs/90-standards/](docs/90-standards/README.md) | 문서 작성 및 운영 규칙 |
| [docs/91-templates/](docs/91-templates/README.md) | 재사용 문서 템플릿 |
| [docs/99-agents/](docs/99-agents/README.md) | Claude 에이전트 프롬프트 |
| [ops/](ops/README.md) | Strimzi/Kafka 매니페스트 예시 |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Kafka | 3.7.x |
| Operator | Strimzi |
