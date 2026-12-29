[jaegung94.lab](../../../README.md) / [모니터링과 관측성](../README.md)

# Grafana

> **첫 질문**　[대시보드 밖에서 쿼리를 바로 시험하려면?](docs/02-datasources-explore/explore-guide.md)

EKS + Grafana 11.x 기준으로 데이터소스, 대시보드, 변수, Explore, Alerting, Provisioning, SLO/온콜 운영을 정리한 개인 학습 문서입니다.

## 빠른 시작

[문서 목차](docs/README.md) · [실습 자료](ops/README.md)

- [처음 볼 문서](docs/01-installation/install.md)
- 설치 방식: Helm / systemd / Docker Compose
- 전체 흐름: 설치 → 데이터소스 → 대시보드/변수 → Explore/Alerting → Provisioning → SLO/운영
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
grafana-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/
│   ├── 02-datasources-explore/
│   ├── 03-dashboards/
│   ├── 04-alerting-slo/
│   ├── 05-operations/
│   ├── 06-practice/
│   ├── 90-standards/
│   ├── 91-templates/
│   └── 99-agents/
└── ops/
    ├── README.md
    └── config/     # Grafana Helm values와 provisioning 예시
```

</details>

## 학습 경로

| 단계 | 문서 |
|------|------|
| 설치 | [install.md](docs/01-installation/install.md) |
| 핵심 개념 | [datasource-guide.md](docs/02-datasources-explore/datasource-guide.md), [dashboard-guide.md](docs/03-dashboards/dashboard-guide.md) |
| 대시보드 | [dashboard-design-guide.md](docs/03-dashboards/dashboard-design-guide.md), [variable-guide.md](docs/03-dashboards/variable-guide.md), [useful-dashboards.md](docs/03-dashboards/useful-dashboards.md) |
| 쿼리/탐색 | [promql-guide.md](docs/02-datasources-explore/promql-guide.md), [logql-guide.md](docs/02-datasources-explore/logql-guide.md), [explore-guide.md](docs/02-datasources-explore/explore-guide.md) |
| 운영 | [alerting-guide.md](docs/04-alerting-slo/alerting-guide.md), [provisioning-guide.md](docs/05-operations/provisioning-guide.md), [slo-guide.md](docs/04-alerting-slo/slo-guide.md) |
| 장애 대응 | [performance-analysis-guide.md](docs/05-operations/performance-analysis-guide.md), [oncall-runbook.md](docs/04-alerting-slo/oncall-runbook.md), [practice.md](docs/06-practice/practice.md) |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Grafana | 11.x |
| Namespace | `monitoring` |
| 주요 데이터소스 | Prometheus/Mimir, Loki, Tempo |
