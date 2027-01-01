[jaegung94.lab](../../../README.md) / [Infrastructure](../../README.md) / [데이터와 메시징](../README.md)

# etcd

etcd를 단일 노드와 클러스터로 구성하고 [스냅샷 백업](docs/04-backup-restore/backup-guide.md)과 복구 절차를 확인합니다.

[전체 문서](docs/README.md) · [실습 자료](ops/README.md)

| 작업 | 관련 문서 |
| --- | --- |
| 구성 | [etcd 설치](docs/01-installation/install.md) · [아키텍처 및 Raft](docs/02-architecture/architecture-guide.md) · [기본 KV 조작](docs/06-operations/basic-operations-guide.md) · [클러스터 구성](docs/03-cluster/cluster-guide.md) |
| 복구와 장애 대응 | [백업 및 복원](docs/04-backup-restore/backup-guide.md) · [고가용성 운영](docs/06-operations/ha-guide.md) · [장애 대응](docs/07-troubleshooting/troubleshooting-guide.md) |
| Kubernetes 연동 | [Kubernetes etcd 저장 구조](docs/05-kubernetes/kube-apiserver-etcd-storage-guide.md) · [대규모 Kubernetes etcd 운영](docs/05-kubernetes/k8s-etcd-ops-guide.md) |

## 디렉터리 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
etcd-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/         # 설치와 업그레이드
│   ├── 02-architecture/         # etcd 구조, Raft, MVCC
│   ├── 03-cluster/              # 3/5노드 클러스터 구성
│   ├── 04-backup-restore/       # 스냅샷 백업과 복원
│   ├── 05-kubernetes/           # kube-apiserver 저장 구조와 k8s 운영
│   ├── 06-operations/           # 기본 명령, HA 운영
│   ├── 07-troubleshooting/      # 장애 진단
│   ├── 90-standards/            # 문서/운영 규칙
│   ├── 91-templates/            # 서비스 문서, 런북, 장애 보고서 템플릿
│   └── 99-agents/               # AI 역할별 작업 지침
└── ops/
    ├── README.md
    ├── install/
    ├── upgrade/
    ├── cluster/
    ├── backup/
    ├── restore/
    └── scripts/
```

</details>

## 환경 정보

| 항목 | 값 |
|---|---|
| 설치 방식 | Helm / systemd / Docker Compose |
| etcd 버전 | `v3.5.x` 권장 |
| 실습 환경 | 로컬 단일 호스트 다중 컨테이너 또는 다중 서버 |

## 클러스터 크기 요약

| 멤버 수 | 쿼럼 | 허용 장애 수 | 용도 |
|---|---:|---:|---|
| 1 | 1 | 0 | 개발/테스트 |
| 3 | 2 | 1 | 운영 최소 권장 |
| 5 | 3 | 2 | 운영 고가용성 권장 |

클러스터는 홀수 멤버 수로 구성합니다. 4노드는 장애 허용 범위가 3노드와 동일하면서 비용만 증가합니다.

<details>
<summary>관련 파일과 참고 자료</summary>

- [etcd-practice — 프로젝트 가이드](assistant-guide.md)

</details>
