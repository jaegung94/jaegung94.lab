[jaegung94.lab](../../../README.md) / [모니터링과 관측성](../README.md)

# Prometheus

> **첫 질문**　[카운터로 초당 요청 수를 계산하려면?](docs/04-query-rules/promql-guide.md)

EKS + kube-prometheus-stack 기준으로 Prometheus 설치, 메트릭 수집, PromQL, 알림, 저장소, 고가용성, 대규모 운영을 정리한 개인 학습 문서입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [첫 문서](docs/01-installation/install.md)
- 설치 방식: Helm / systemd / Docker Compose
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | 설치, 아키텍처, 메트릭, PromQL, 알림, 저장소, 운영 문서 |
| [ops/](ops/README.md) | Helm values와 Kubernetes 매니페스트 예시 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 상세 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
prometheus-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/
│   ├── 02-architecture/
│   ├── 03-scrape-exporters/
│   ├── 04-query-rules/
│   ├── 05-storage-remote-write/
│   ├── 06-operations/
│   ├── 07-practice/
│   ├── 90-standards/
│   ├── 91-templates/
│   └── 99-agents/
└── ops/
    ├── README.md
    └── config/
```

</details>

## 학습 경로

| 단계 | 문서 |
|------|------|
| 설치 | [install.md](docs/01-installation/install.md) |
| 핵심 개념 | [architecture-guide.md](docs/02-architecture/architecture-guide.md), [metrics-types-guide.md](docs/03-scrape-exporters/metrics-types-guide.md) |
| 쿼리 | [promql-guide.md](docs/04-query-rules/promql-guide.md), [recording-rules-guide.md](docs/04-query-rules/recording-rules-guide.md) |
| Kubernetes 연동 | [service-monitor-guide.md](docs/03-scrape-exporters/service-monitor-guide.md), [exporters-guide.md](docs/03-scrape-exporters/exporters-guide.md) |
| 알림/저장소 | [alerting-guide.md](docs/04-query-rules/alerting-guide.md), [storage-guide.md](docs/05-storage-remote-write/storage-guide.md), [remote-write-guide.md](docs/05-storage-remote-write/remote-write-guide.md) |
| 운영 | [ha-guide.md](docs/06-operations/ha-guide.md), [large-scale-operations-guide.md](docs/06-operations/large-scale-operations-guide.md), [troubleshooting-guide.md](docs/06-operations/troubleshooting-guide.md) |
| 통합 | [grafana-integration-guide.md](docs/06-operations/grafana-integration-guide.md), [e2e-practice.md](docs/07-practice/e2e-practice.md) |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| 배포 | kube-prometheus-stack Helm Chart |
| Namespace | `monitoring` |
| Storage | EBS PVC |
| Remote storage | Grafana Mimir |
