[jaegung94.lab](../../../README.md) / [Infrastructure](../../README.md) / [컨테이너와 배포](../README.md)

# Harbor

EKS에 Harbor를 설치하고 프로젝트 권한에 따라 [컨테이너 이미지 업로드와 다운로드](docs/03-artifacts/push-pull-guide.md)가 허용되는지 확인합니다.

[전체 문서](docs/README.md) · [실습 자료](ops/README.md)

| 작업 | 관련 문서 |
| --- | --- |
| 설치와 접근 권한 | [Harbor 설치](docs/01-installation/install.md) · [프로젝트/사용자/RBAC](docs/04-access-control/project-guide.md) · [Robot Account](docs/04-access-control/robot-account-guide.md) |
| 이미지 관리 | [이미지 Push/Pull](docs/03-artifacts/push-pull-guide.md) · [이미지 스캐닝](docs/06-security/scanning-guide.md) · [Tag 보존 정책](docs/05-policies/retention-guide.md) · [Replication](docs/07-distribution/replication-guide.md) · [Proxy Cache](docs/07-distribution/proxy-cache-guide.md) |
| 연동 | [Webhook](docs/08-integrations/webhook-guide.md) · [Helm Chart Registry](docs/03-artifacts/helm-chart-guide.md) · [통합 실습](docs/10-tutorials/e2e-practice.md) |
| 운영 | [HA 아키텍처](docs/02-architecture/ha-architecture-guide.md) · [장애 대응](docs/09-operations/troubleshooting-guide.md) |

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

<details>
<summary>관련 파일과 참고 자료</summary>

- [harbor-practice — 프로젝트 가이드](assistant-guide.md)

</details>
