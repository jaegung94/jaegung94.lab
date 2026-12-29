[jaegung94.lab](../../../README.md) / [Infrastructure](../../infrastructure/README.md) / [컨테이너와 배포](../README.md)

# KEDA

[Kafka 소비자 지연](docs/03-scalers/kafka-scaler.md)을 기준으로 Pod 수를 조절합니다. 큐에 쌓인 메시지가 줄어들 때 복제본 수가 어떻게 바뀌는지도 확인합니다.

> **실행 전 확인** · Kafka와 Redis용 `secret.example.yaml`은 구조 예시입니다. `REPLACE_ME`를 그대로 배포하지 마세요.

[전체 문서](docs/README.md) · [실습 자료](ops/README.md) · [AI 작업 지침](assistant-guide.md)

| 작업 | 관련 문서 |
| --- | --- |
| 구성 | [KEDA 설치](docs/01-installation/install.md) · [ScaledObject](docs/02-concepts/scaledobject-guide.md) · [ScaledJob](docs/02-concepts/scaledjob-guide.md) · [TriggerAuthentication](docs/02-concepts/triggerauth-guide.md) |
| 확장 기준 | [Kafka scaler](docs/03-scalers/kafka-scaler.md) · [Redis](docs/03-scalers/redis-scaler.md) · [Prometheus](docs/03-scalers/prometheus-scaler.md) · [CloudWatch](docs/03-scalers/cloudwatch-scaler.md) · [Cron](docs/03-scalers/cron-scaler.md) |
| 실습과 운영 | [Kafka 실습](docs/04-tutorials/hands-on.md) · [업그레이드](docs/01-installation/upgrade/README.md) |

## 디렉터리 구조

<details>
<summary>폴더 구성 펼치기</summary>

```text
keda-practice/
├── README.md
├── assistant-guide.md
├── docs/
│   ├── README.md
│   ├── 01-installation/         # 설치와 업그레이드
│   ├── 02-concepts/             # ScaledObject, ScaledJob, TriggerAuthentication
│   ├── 03-scalers/              # Kafka, Cron, Redis, Prometheus, CloudWatch scaler
│   ├── 04-tutorials/            # hands-on 실습
│   ├── 90-standards/            # 문서/운영 규칙
│   ├── 91-templates/            # 서비스 문서, 런북, 장애 보고서 템플릿
│   └── 99-agents/               # AI 역할별 작업 지침
└── ops/
    ├── README.md     # 운영 자산 설명
    ├── install/      # Helm 설치 스크립트와 values
    ├── upgrade/      # 업그레이드 스크립트
    └── manifests/    # scaler별 Kubernetes 매니페스트
```

</details>

## 문서 분류

| 분류 | 내용 |
|------|------|
| 설치 | KEDA Helm 설치, 업그레이드, 제거 |
| 핵심 개념 | ScaledObject, ScaledJob, TriggerAuthentication |
| Scaler | Kafka, Cron, Redis, Prometheus, CloudWatch |
| 실습/운영 | Hands-on, 운영 매니페스트, 확인 명령어 |
| 문서 운영 | 작성 규칙, 템플릿, AI 작업 지침 |

## 환경

| 항목 | 값 |
|------|-----|
| Platform | EKS |
| KEDA | 2.16.1 |
| Kubernetes | v1.27 이상 |
| KEDA Namespace | `keda` |
| App Namespace | `default` |

## 핵심 개념

KEDA는 외부 이벤트 소스의 메트릭을 읽고 Kubernetes HPA를 관리해 워크로드를 자동으로 조정합니다.

```text
External Event Source
  -> KEDA Operator
  -> External Metrics API / HPA
  -> Deployment, StatefulSet, Job
```

Scale to Zero를 사용하면 이벤트가 없을 때 파드를 `0`개까지 줄이고, 이벤트가 다시 생기면 워크로드를 기동할 수 있습니다.
