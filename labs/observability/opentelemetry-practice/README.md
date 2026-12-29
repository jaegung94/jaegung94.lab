[jaegung94.lab](../../../README.md) / [Observability](../README.md)

# OpenTelemetry

[트레이스와 스팬](docs/03-signals/tracing-guide.md)으로 요청과 하위 작업을 연결하고 Collector가 각 신호를 전송하는 경로를 확인합니다.

[전체 문서](docs/README.md) · [실습 자료](ops/README.md)

| 작업 | 관련 문서 |
| --- | --- |
| 설치와 구성 | [설치 안내](docs/01-installation/install.md) · [EKS에 Helm으로 설치하기](docs/01-installation/install-helm.md) · [아키텍처](docs/02-architecture/architecture-guide.md) · [Collector 파이프라인](docs/05-collector/collector-guide.md) |
| 수집 신호 | [Tracing](docs/03-signals/tracing-guide.md) · [Metrics](docs/03-signals/metrics-guide.md) · [Logging](docs/03-signals/logging-guide.md) |
| 계측과 전송 | [계측](docs/04-instrumentation/instrumentation-guide.md) · [샘플링](docs/04-instrumentation/sampling-guide.md) · [백엔드 연동](docs/04-instrumentation/backend-integration-guide.md) |
| 검증 | [통합 실습](docs/06-practice/otel-demo-test.md) · [장애 대응](docs/07-operations/troubleshooting-guide.md) |

## 디렉터리 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
opentelemetry-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/         # 설치/업그레이드
│   ├── 02-architecture/
│   ├── 03-signals/
│   ├── 04-instrumentation/
│   ├── 05-collector/
│   ├── 06-practice/
│   ├── 07-operations/
│   ├── 90-standards/            # 문서/운영 규칙
│   ├── 91-templates/            # 서비스 문서, 런북, 장애 보고서 템플릿
│   └── 99-agents/               # AI 역할별 작업 지침
└── ops/
    ├── README.md  # 운영 자산 설명
    └── config/    # Collector, Instrumentation, 샘플 앱 매니페스트
```

</details>

## 문서 분류

| 분류 | 내용 |
|------|------|
| 설치 | Helm, systemd, Docker Compose, 업그레이드 |
| 핵심 개념 | 아키텍처, Collector, trace/metric/log |
| 구현 | 계측, 샘플링, 백엔드 연동 |
| 실습/운영 | End-to-End 테스트, 트러블슈팅, 운영 자산 |
| 문서 운영 | 작성 규칙, 템플릿, AI 작업 지침 |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| Operator | OpenTelemetry Operator |
| Collector | OpenTelemetry Collector Contrib |
| Namespace | `monitoring` |
| Backends | Tempo, Prometheus, Loki, Grafana |

## 운영 자산

실제 적용 가능한 Collector, Instrumentation, 샘플 앱 매니페스트는 [ops/README.md](ops/README.md)와 [ops/config/](ops/config/) 아래에 둡니다.
