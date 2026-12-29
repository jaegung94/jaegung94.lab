[jaegung94.lab](../../../README.md) / [Infrastructure](../../infrastructure/README.md) / [컨테이너와 배포](../README.md)

# Docker 이미지와 컨테이너

[이미지 레이어와 캐시](docs/03-concepts/image-guide.md)를 비교하고 Compose로 여러 컨테이너를 함께 실행합니다.

> **실행 전 확인** · PostgreSQL과 Grafana를 포함하는 Compose 파일은 각각 `POSTGRES_PASSWORD`와 `GF_SECURITY_ADMIN_PASSWORD` 환경변수가 필요합니다. 값을 파일에 커밋하지 마세요.

[전체 문서](docs/README.md) · [설치 방법](docs/02-getting-started/install.md) · [실습 자료](ops/README.md) · [AI 작업 지침](assistant-guide.md)

---

## 환경 정보

| 항목 | 값 |
|---|---|
| 플랫폼 | Linux (Ubuntu 22.04 / Amazon Linux 2023) |
| Docker 버전 | `26.x` 이상 권장 |
| Docker Compose | `v2` (플러그인 방식) |
| 실습 방식 | 로컬 또는 EC2 인스턴스 |

---

## 빠른 시작 (Quick Start)

```bash
# Docker 설치 확인
docker version
docker compose version

# Hello World
docker run --rm hello-world

# 컨테이너 실행 예시
docker run -d -p 8080:80 --name my-nginx nginx:alpine
curl http://localhost:8080
```

---

## 학습 경로

### 1단계: 설치
- [Docker 설치](./docs/02-getting-started/install.md)

### 2단계: 핵심 개념
- [아키텍처 개요](./docs/03-concepts/architecture-guide.md)
- [이미지 관리](./docs/03-concepts/image-guide.md)
- [네트워크](./docs/03-concepts/network-guide.md)
- [볼륨 (데이터 관리)](./docs/03-concepts/volume-guide.md)

### 3단계: 멀티 컨테이너
- [Docker Compose](./docs/04-compose/compose-guide.md)

### 4단계: 문제 해결
- [트러블슈팅 가이드](./docs/05-operations/troubleshooting-guide.md)

---

## 상세 구조

<details>
<summary>폴더 구성 펼치기</summary>

```
docker-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/
│   ├── 02-getting-started/
│   ├── 03-concepts/
│   ├── 04-compose/
│   ├── 05-operations/
│   ├── 90-standards/
│   ├── 91-templates/
│   └── 99-agents/
└── ops/
    ├── README.md
    ├── cli/
    ├── compose/
    ├── dockerfiles/
    ├── install/
    ├── scripts/
    └── upgrade/
```

</details>

---

## 아키텍처 요약

```
┌─────────────────────────────────────────────────────┐
│                    Docker Host                       │
│                                                      │
│  docker CLI ──▶ Docker Daemon (dockerd)              │
│                       │                              │
│              ┌────────┴─────────┐                   │
│              │                  │                    │
│         containerd          Docker API               │
│              │                                       │
│      ┌───────┴──────────┐                           │
│      │                  │                            │
│  Container A        Container B                      │
│  (namespace +        (namespace +                    │
│   cgroup)             cgroup)                        │
│                                                      │
│  Images ──▶ Registry (Docker Hub / ECR / Harbor)    │
│  Volumes ──▶ /var/lib/docker/volumes/               │
│  Networks ──▶ bridge0 / custom bridge / host        │
└─────────────────────────────────────────────────────┘
```

| 개념 | 설명 |
|---|---|
| **Image** | 컨테이너의 읽기 전용 템플릿 (Dockerfile로 빌드) |
| **Container** | 이미지를 실행한 격리된 프로세스 |
| **Volume** | 컨테이너 외부에 데이터를 영속 저장하는 공간 |
| **Network** | 컨테이너 간 통신을 위한 가상 네트워크 |
| **Registry** | 이미지를 저장하고 배포하는 저장소 |

---

## 참고 링크

- [Docker 공식 문서](https://docs.docker.com/)
- [Docker Hub](https://hub.docker.com/)
- [Dockerfile 레퍼런스](https://docs.docker.com/reference/dockerfile/)
- [Compose 파일 레퍼런스](https://docs.docker.com/reference/compose-file/)
