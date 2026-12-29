[jaegung94.lab](../../../README.md) / [모니터링과 관측성](../README.md)

# VictoriaMetrics

> **첫 질문**　[vmagent는 메트릭을 어디로 전달할까?](docs/03-ingestion-storage/vmagent-guide.md)

EKS + VictoriaMetrics Cluster 기준으로 메트릭 저장소, vmagent, vminsert/vmstorage/vmselect, Grafana 연동, 알림, 고가용성을 정리한 개인 학습 문서입니다.

## 빠른 시작

[문서 목차](docs/README.md) · [실습 자료](ops/README.md)

- [처음 볼 문서](docs/01-installation/install.md)
- 설치 방식: Helm / systemd / Docker Compose
- 전체 흐름: 설치 → 아키텍처/스토리지 → vmagent/remote write → Grafana → 규칙/알림 → 운영
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
victoriametrics-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/
│   ├── 02-architecture/
│   ├── 03-ingestion-storage/
│   ├── 04-query-alerting/
│   ├── 05-operations/
│   ├── 90-standards/
│   ├── 91-templates/
│   └── 99-agents/
└── ops/
    ├── README.md
    └── config/     # Helm values, VM CRD, remote_write 예시
```

</details>

## 학습 경로

| 단계 | 문서 |
|------|------|
| 설치 | [install.md](docs/01-installation/install.md) |
| 핵심 개념 | [architecture-guide.md](docs/02-architecture/architecture-guide.md), [storage-guide.md](docs/03-ingestion-storage/storage-guide.md) |
| 데이터 흐름 | [vmagent-guide.md](docs/03-ingestion-storage/vmagent-guide.md), [grafana-datasource-guide.md](docs/04-query-alerting/grafana-datasource-guide.md) |
| 규칙/알림 | [recording-rules-guide.md](docs/03-ingestion-storage/recording-rules-guide.md), [alerting-guide.md](docs/04-query-alerting/alerting-guide.md) |
| 운영 | [ha-guide.md](docs/05-operations/ha-guide.md), [monitoring-guide.md](docs/05-operations/monitoring-guide.md), [troubleshooting-guide.md](docs/05-operations/troubleshooting-guide.md) |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Chart | `vm/victoria-metrics-k8s-stack` |
| Namespace | `monitoring` |
| Storage | EBS gp3 |
| Region | `ap-northeast-2` |
