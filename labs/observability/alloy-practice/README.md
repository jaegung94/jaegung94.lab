[jaegung94.lab](../../../README.md) / [모니터링과 관측성](../README.md)

# Grafana Alloy

> **첫 질문**　[새로 뜬 Pod를 수집기가 어떻게 찾을까?](docs/02-architecture-config/kubernetes-discovery-guide.md)

EKS + Grafana Alloy 기준으로 metrics/logs/traces 파이프라인, River 설정 언어, Kubernetes discovery, OpenTelemetry 통합, 클러스터링 운영을 정리한 개인 학습 문서입니다.

## 빠른 시작

[문서 목차](docs/README.md) · [실습 자료](ops/README.md)

- [처음 볼 문서](docs/01-installation/install.md)
- 설치 방식: Helm / systemd / Docker Compose
- 전체 흐름: 설치 → 아키텍처/River → Kubernetes discovery → metrics/logs/traces → OTel 통합 → 운영
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
alloy-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/
│   ├── 02-architecture-config/
│   ├── 03-signals-pipelines/
│   ├── 04-operations/
│   ├── 05-practice/
│   ├── 90-standards/
│   ├── 91-templates/
│   └── 99-agents/
└── ops/
    ├── README.md
    └── config/     # Alloy Helm values와 River 설정 예시
```

</details>

## 학습 경로

| 단계 | 문서 |
|------|------|
| 설치 | [install.md](docs/01-installation/install.md) |
| 핵심 개념 | [architecture-guide.md](docs/02-architecture-config/architecture-guide.md), [config-language-guide.md](docs/02-architecture-config/config-language-guide.md), [kubernetes-discovery-guide.md](docs/02-architecture-config/kubernetes-discovery-guide.md) |
| Pipeline | [metrics-guide.md](docs/03-signals-pipelines/metrics-guide.md), [logs-guide.md](docs/03-signals-pipelines/logs-guide.md), [traces-guide.md](docs/03-signals-pipelines/traces-guide.md) |
| 통합 | [otel-guide.md](docs/03-signals-pipelines/otel-guide.md), [e2e-practice.md](docs/05-practice/e2e-practice.md) |
| 운영 | [clustering-guide.md](docs/02-architecture-config/clustering-guide.md), [monitoring-guide.md](docs/04-operations/monitoring-guide.md), [troubleshooting-guide.md](docs/04-operations/troubleshooting-guide.md) |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Chart | `grafana/alloy` |
| Namespace | `monitoring` |
| Metrics backend | Grafana Mimir |
| Logs backend | Grafana Loki |
| Traces backend | Grafana Tempo |
