[jaegung94.lab](../../../README.md) / [컨테이너와 배포](../README.md)

# Harbor

> **첫 질문**　[이미지를 저장소에 올리고 다시 내려받으려면?](docs/03-artifacts/push-pull-guide.md)

EKS 환경에서 Harbor Container Registry를 설치하고 프로젝트/RBAC, 이미지 push/pull, 취약점 스캔, 복제, 프록시 캐시, HA 운영까지 학습하는 실습 저장소입니다.

## 먼저 볼 문서

| 목적 | 문서 |
|------|------|
| 전체 문서 목차 보기 | [docs/README.md](docs/README.md) |
| Harbor 설치하기 | [docs/01-installation/install.md](docs/01-installation/install.md) |
| 프로젝트와 권한 이해하기 | [docs/04-access-control/project-guide.md](docs/04-access-control/project-guide.md) |
| 이미지 Push/Pull 실습하기 | [docs/03-artifacts/push-pull-guide.md](docs/03-artifacts/push-pull-guide.md) |
| Robot Account로 CI/CD 연동하기 | [docs/04-access-control/robot-account-guide.md](docs/04-access-control/robot-account-guide.md) |
| 취약점 스캔 설정하기 | [docs/06-security/scanning-guide.md](docs/06-security/scanning-guide.md) |
| End-to-End 실습하기 | [docs/10-tutorials/e2e-practice.md](docs/10-tutorials/e2e-practice.md) |
| 운영 자산 확인하기 | [ops/README.md](ops/README.md) |

## 추천 학습 순서

1. [Harbor 설치](docs/01-installation/install.md)
2. [프로젝트/사용자/RBAC](docs/04-access-control/project-guide.md)
3. [이미지 Push/Pull](docs/03-artifacts/push-pull-guide.md)
4. [Robot Account](docs/04-access-control/robot-account-guide.md)
5. [이미지 스캐닝](docs/06-security/scanning-guide.md)
6. [Tag 보존 정책](docs/05-policies/retention-guide.md)
7. [Replication](docs/07-distribution/replication-guide.md), [Proxy Cache](docs/07-distribution/proxy-cache-guide.md)
8. [Webhook](docs/08-integrations/webhook-guide.md), [Helm Chart Registry](docs/03-artifacts/helm-chart-guide.md)
9. [HA 아키텍처](docs/02-architecture/ha-architecture-guide.md)
10. [End-to-End 실습](docs/10-tutorials/e2e-practice.md)
11. [트러블슈팅](docs/09-operations/troubleshooting-guide.md)

## 디렉터리 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
harbor-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/         # 설치와 업그레이드
│   ├── 02-architecture/         # HA 아키텍처와 백업
│   ├── 03-artifacts/            # 이미지 Push/Pull, Helm Chart Registry
│   ├── 04-access-control/       # 프로젝트, 사용자, RBAC, Robot Account
│   ├── 05-policies/             # 보존 정책
│   ├── 06-security/             # Trivy 취약점 스캔
│   ├── 07-distribution/         # Replication, Proxy Cache
│   ├── 08-integrations/         # Webhook
│   ├── 09-operations/           # 트러블슈팅
│   ├── 10-tutorials/            # End-to-End 실습
│   ├── 90-standards/            # 문서/운영 규칙
│   ├── 91-templates/            # 서비스 문서, 런북, 장애 보고서 템플릿
│   └── 99-agents/               # AI 역할별 작업 지침
└── ops/
    ├── README.md
    ├── install/
    ├── upgrade/
    ├── values/
    ├── projects/
    ├── robot-accounts/
    └── replication/
```

</details>

## 환경 정보

| 항목 | 값 |
|---|---|
| 플랫폼 | AWS EKS |
| Harbor Helm Chart | `bitnami/harbor` |
| 네임스페이스 | `harbor` |
| 스토리지 | S3 (IRSA 인증) + EBS gp3 (PVC) |
| 리전 | `ap-northeast-2` |
| 도메인 | `harbor.example.com` |
