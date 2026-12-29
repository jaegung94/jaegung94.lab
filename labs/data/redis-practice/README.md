[jaegung94.lab](../../../README.md) / [데이터와 메시징](../README.md)

# Redis

> **첫 질문**　[순위표와 중복 없는 목록에는 어떤 자료형이 맞을까?](docs/02-data-structures/data-type-selection.md)

Redis를 systemd, Docker Compose, 패키지/tar, Kubernetes/Helm 관점에서 학습하고 운영 절차를 정리하는 개인 학습 공간입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [설치 방식 선택](docs/01-installation/README.md)
- [첫 문서](docs/02-data-structures/string-hash.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | Redis 설치, 자료구조, 운영, 성능, 보안, 관측 문서 |
| [docs/90-standards/](docs/90-standards/README.md) | 문서 작성 및 운영 규칙 |
| [docs/91-templates/](docs/91-templates/README.md) | 재사용 문서 템플릿 |
| [docs/99-agents/](docs/99-agents/README.md) | Claude 에이전트 프롬프트 |
| [ops/](ops/README.md) | redis.conf, systemd unit, Docker Compose, Helm values 예시 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | VM/systemd, Docker Compose, Kubernetes |
| Redis | 7.x |
| 배포 | systemd 우선, Docker Compose는 개발/검증, Helm은 Kubernetes 운영 역량이 있을 때 |
