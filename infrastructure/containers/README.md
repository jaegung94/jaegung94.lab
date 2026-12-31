[jaegung94.lab](../../README.md) / [Infrastructure](../README.md)

# 컨테이너와 배포

## 빌드와 배포

| 도구 | 실습 |
| --- | --- |
| [Docker](docker-practice/README.md) | [이미지 레이어와 빌드 캐시 확인](docker-practice/docs/03-concepts/image-guide.md) |
| [Harbor](harbor-practice/README.md) | [이미지 업로드와 다운로드](harbor-practice/docs/03-artifacts/push-pull-guide.md) |
| [Helm](helm-practice/README.md) | [환경별 설정값으로 배포 파일 생성](helm-practice/docs/03-core/values-template-guide.md) |
| [Kubernetes](k8s-basic/README.md) | [Pod의 실행 상태와 요청 처리 준비 상태 확인](k8s-basic/docs/03-workloads-and-objects/pod.md) |
| [Kyverno](kyverno-practice/README.md) | [정책을 위반한 리소스의 배포 차단](kyverno-practice/docs/02-guides/validate-policy-guide.md) |

Helm 실습에는 [my-app](helm-practice/ops/charts/my-app/)과 [production-app](helm-practice/ops/charts/production-app/)을 사용합니다. 원본 Helmfile에서 참조하는 일부 차트와 환경 파일이 빠져 있으므로 전체 환경을 한 번에 동기화하지 마세요.

## 자동 확장

- **[KEDA](keda-practice/README.md)** · [Kafka 소비자 지연](keda-practice/docs/03-scalers/kafka-scaler.md)을 기준으로 필요한 Pod 수를 조정합니다.
- **[Karpenter](karpenter-practice/README.md)** · Pod를 배치할 자원이 부족할 때 [NodePool의 조건](karpenter-practice/docs/03-core/nodepool-guide.md)에 맞는 노드를 추가합니다.

[Kafka 소비자 그룹](../data/kafka-practice/docs/01-core-concepts/consumer-group.md)의 파티션 수를 확인한 뒤 [확장 실습](keda-practice/docs/04-tutorials/hands-on.md)에서 소비자 수와 처리 지연을 비교합니다.

[Helm 차트와 Kubernetes 예제의 출처 및 라이선스 고지](THIRD_PARTY_NOTICES.md)
