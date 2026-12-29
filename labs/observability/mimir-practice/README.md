[jaegung94.lab](../../../README.md) / [Observability](../README.md)

# Grafana Mimir

[Remote Write](docs/03-ingestion/remote-write-guide.md)로 메트릭을 전송하고 Grafana Mimir가 장기 보관한 데이터를 조회합니다.

[전체 문서](docs/README.md) · [실습 자료](ops/README.md)

| 작업 | 관련 문서 |
| --- | --- |
| 구성과 저장 | [Mimir 설치](docs/01-installation/install.md) · [아키텍처](docs/02-architecture/architecture-guide.md) · [스토리지](docs/04-storage/storage-guide.md) · [멀티 테넌시](docs/07-tenancy/multi-tenancy-guide.md) |
| 수집과 조회 | [Remote Write](docs/03-ingestion/remote-write-guide.md) · [Grafana 데이터소스](docs/05-query/grafana-datasource-guide.md) · [통합 실습](docs/10-tutorials/e2e-practice.md) |
| 규칙과 알림 | [Recording Rules](docs/06-rules-alerting/recording-rules-guide.md) · [Alerting](docs/06-rules-alerting/alerting-guide.md) |
| 운영 | [Compactor](docs/09-operations/compactor-guide.md) · [HA](docs/09-operations/ha-guide.md) · [Monitoring](docs/09-operations/monitoring-guide.md) · [GitOps](docs/08-delivery/gitops-guide.md) · [장애 대응](docs/09-operations/troubleshooting-guide.md) |

## 디렉터리 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
mimir-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/         # 설치와 업그레이드
│   ├── 02-architecture/         # Mimir 컴포넌트와 read/write path
│   ├── 03-ingestion/            # Prometheus remote_write
│   ├── 04-storage/              # S3, IRSA, 블록 저장소
│   ├── 05-query/                # Grafana 데이터소스와 조회
│   ├── 06-rules-alerting/       # Recording Rules, Alerting
│   ├── 07-tenancy/              # 멀티 테넌시와 tenant limits
│   ├── 08-delivery/             # GitOps 기반 규칙 관리
│   ├── 09-operations/           # Compactor, HA, monitoring, troubleshooting
│   ├── 10-tutorials/            # End-to-End 실습
│   ├── 90-standards/            # 문서/운영 규칙
│   ├── 91-templates/            # 서비스 문서, 런북, 장애 보고서 템플릿
│   └── 99-agents/               # AI 역할별 작업 지침
└── ops/
    ├── README.md
    └── config/       # Mimir Helm values와 Prometheus remote_write 예시
```

</details>

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Chart | `grafana/mimir-distributed` |
| Namespace | `monitoring` |
| Storage | S3 + IRSA |
| Region | `ap-northeast-2` |
