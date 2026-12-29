[jaegung94.lab](../../README.md) / [주제별 서가](../../README.md#주제별-서가)

# 컨테이너와 배포

처음이라면 Docker 이미지가 Kubernetes에서 Pod로 실행되는 과정부터 보세요. 처리할 일이 밀릴 때는 Pod 수를 늘리는 KEDA와 노드를 추가하는 Karpenter를 함께 살펴보세요.

| 실습 안내서 | 궁금한 내용부터 읽기 |
| --- | --- |
| **[Docker](docker-practice/README.md)** | [이미지를 다시 빌드할 때 어떤 레이어를 재사용할까?](docker-practice/docs/03-concepts/image-guide.md) |
| **[Kubernetes](k8s-basic/README.md)** | [Pod가 요청을 받을 준비가 됐는지 어떻게 확인할까?](k8s-basic/docs/03-workloads-and-objects/pod.md) |
| **[Helm](helm-practice/README.md)** | [같은 차트에 환경마다 다른 값을 넣으려면?](helm-practice/docs/03-core/values-template-guide.md) |
| **[Harbor](harbor-practice/README.md)** | [이미지를 저장소에 올리고 다시 내려받으려면?](harbor-practice/docs/03-artifacts/push-pull-guide.md) |
| **[Karpenter](karpenter-practice/README.md)** | [Pod를 배치할 노드의 조건은 어디에 적을까?](karpenter-practice/docs/03-core/nodepool-guide.md) |
| **[KEDA](keda-practice/README.md)** | [Kafka에 쌓인 메시지 수를 기준으로 소비자를 늘리려면?](keda-practice/docs/03-scalers/kafka-scaler.md) |
| **[Kyverno](kyverno-practice/README.md)** | [클러스터 규칙을 어긴 배포를 어떻게 막을까?](kyverno-practice/docs/02-guides/validate-policy-guide.md) |

## 이어서 해 볼 실험

[Kafka 소비자 그룹](../data/kafka-practice/docs/01-core-concepts/consumer-group.md)에서 파티션 수를 확인하고 [KEDA 실습](keda-practice/docs/04-tutorials/hands-on.md)에서 소비자 수가 어떻게 변하는지 살펴보세요.

[블록체인 노드 배포 사례](../projects/crypto-domain/docs/kubernetes/node-deployment.md)에서 Pod가 다시 만들어질 때 어떤 데이터를 보존해야 하는지 찾아보세요.

<details>
<summary>문서 목차와 실습 파일 모아 보기</summary>

**Docker** · [문서](docker-practice/docs/README.md) · [실습 파일](docker-practice/ops/README.md) · [원본 가이드](docker-practice/assistant-guide.md)<br>
이미지 빌드, 네트워크, 볼륨과 Compose

**Kubernetes** · [문서](k8s-basic/docs/README.md) · [실습 파일](k8s-basic/ops/README.md) · [원본 가이드](k8s-basic/assistant-guide.md)<br>
쿠버네티스 오브젝트, 보안, 컨트롤러와 운영 진단

**Helm** · [문서](helm-practice/docs/README.md) · [실습 파일](helm-practice/ops/README.md) · [원본 가이드](helm-practice/assistant-guide.md)<br>
차트 템플릿, 환경별 값과 배포 관리

**Harbor** · [문서](harbor-practice/docs/README.md) · [실습 파일](harbor-practice/ops/README.md) · [원본 가이드](harbor-practice/assistant-guide.md)<br>
컨테이너 이미지 레지스트리, 복제 및 접근 관리

**Karpenter** · [문서](karpenter-practice/docs/README.md) · [실습 파일](karpenter-practice/ops/README.md) · [원본 가이드](karpenter-practice/assistant-guide.md)<br>
EKS 노드 프로비저닝과 비용 최적화

**KEDA** · [문서](keda-practice/docs/README.md) · [실습 파일](keda-practice/ops/README.md) · [원본 가이드](keda-practice/assistant-guide.md)<br>
큐와 메트릭 기반 워크로드 자동 확장

**Kyverno** · [문서](kyverno-practice/docs/README.md) · [실습 파일](kyverno-practice/ops/README.md) · [원본 가이드](kyverno-practice/assistant-guide.md)<br>
리소스 정책, 검증과 이미지 서명 확인

</details>

## 차트 실습 범위

먼저 [my-app](helm-practice/ops/charts/my-app/)과 [production-app](helm-practice/ops/charts/production-app/)으로 시작하세요. 원본 Helmfile의 frontend 차트와 worker 일부 환경 파일·템플릿은 예제에 없습니다. 인프라 차트에도 별도 의존성이 있습니다. 전체 환경을 바로 동기화하지 마세요.

[첫 실험 노트](../README.md) · [원본 커밋](../../SOURCES.md)
