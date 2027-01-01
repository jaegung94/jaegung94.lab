[← Fundamentals](../README.md) · [응용 예제](practice.md)

# 컨테이너와 오케스트레이션

> **적용 범위** Linux 노드의 Kubernetes Pod(core/v1), Deployment(apps/v1), PodDisruptionBudget(policy/v1). 일반적인 Service와 컨테이너별 자원 요청을 전제로 하며 선택 기능과 버전별 기본값은 제외합니다.

이미지를 배포한다는 선언은 특정 시각에 모든 노드가 같은 프로세스를 실행한다는 뜻이 아닙니다. API에 원하는 상태가 기록되고, 각 제어 루프가 현재 상태와 비교해 작업한 뒤 결과가 다시 보고됩니다. 어느 단계까지 진행했는지 구분해야 배포 실패와 서비스 실패를 나눌 수 있습니다.

## 이미지가 요청을 받기까지

1. [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)가 Pod 템플릿 변경을 반영할 ReplicaSet의 규모를 조정합니다. 복제본 수 변경만으로 템플릿이 새 버전이 되지는 않습니다.
2. 스케줄러가 아직 배치되지 않은 Pod의 요청량과 노드의 할당 가능 자원, 배치 제약을 비교합니다. 전체 클러스터에 여유가 있어도 한 노드에서 요구 조건을 동시에 만족해야 합니다.
3. 노드의 kubelet과 런타임이 [이미지](https://kubernetes.io/docs/concepts/containers/images/)와 볼륨, 네트워크를 준비합니다. 같은 태그가 바뀔 수 있으므로 재현할 빌드는 다이제스트로 대조합니다.
4. 준비 상태가 [EndpointSlice](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)에 반영되고 데이터 경로가 갱신됩니다. 외부 로드 밸런서의 상태 검사와 기존 연결의 종료는 별도로 진행될 수 있습니다.

## 자원 요청과 사용 한도

[요청과 한도](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)는 서로 다른 질문에 답합니다. CPU 요청은 배치 판단과 경합 시 지분의 기준이 됩니다. CPU 한도에 부딪힌 작업은 주기적으로 제한돼 지연이 늘 수 있습니다. 메모리는 같은 방식으로 실행 시간만 줄여 해결하기 어렵습니다. 회수하지 못하면 프로세스가 종료될 수 있습니다.

노드의 여유 CPU가 a, 메모리가 b이고 각 Pod 요청이 c, d라면 동일한 Pod의 추가 배치 수는 이상적으로 min(⌊a/c⌋, ⌊b/d⌋) 이하입니다. 각 값은 양수이고 다른 제약은 없다는 가정입니다. 실제로는 초기화 컨테이너 요청, 런타임 오버헤드, 장치, 영역 분산과 볼륨 위치까지 봅니다. 여러 노드의 작은 여유를 합쳐 큰 Pod 하나를 배치할 수는 없습니다.

## 준비, 종료, 장애를 구분하기

[Pod 생명주기](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)에서 startup 검사는 시작이 끝날 때까지 다른 검사를 늦춥니다. readiness 실패는 일반적인 신규 요청 배정에서 제외하는 신호이고 liveness 실패는 재시작을 유도합니다. 공유 저장소 지연을 liveness에 그대로 연결하면 여러 인스턴스가 동시에 재시작해 복구에 필요한 용량까지 잃을 수 있습니다.

종료 유예 시간에는 종료 훅과 프로세스 정리가 모두 들어갑니다. 엔드포인트 변경이 전파되는 동안 늦게 도착한 요청과 이미 열린 연결을 어떻게 마칠지 정합니다. 유예 시간이 짧으면 장기 요청이 잘리고, 길면 종료 중인 Pod가 자원을 계속 점유합니다.

## 장애 중에도 배포할 수 있는가

롤링 배포에서는 `maxSurge`와 `maxUnavailable`을 함께 봅니다. 새 Pod를 놓을 공간이 없고 기존 Pod도 줄일 수 없으면 진행이 멈춥니다. 종료 중인 Pod까지 고려해 실제 자원 사용 피크를 확인합니다. [PDB](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)는 Eviction API를 따르는 자발적 중단을 제한합니다. 노드 고장이나 Deployment 자체의 롤링 정책을 대체하지 않습니다.

복구 시에는 미배치 이유, 이미지 가져오기, 직전 종료 사유, 준비 검사 실패, 실제 엔드포인트 순으로 확인합니다. 새 Pod 수가 목표치에 도달해도 영역별 정상 대상 수와 실제 요청 성공이 회복되기 전에는 다음 노드 작업을 보류합니다.

## 이어서 보기

[컨테이너 실행과 점검 예제](practice.md) · [격리 원리](advanced/container-internals.md) · [Kubernetes 내부 구조](advanced/kubernetes-deep-dive.md) · [배포와 확장](../../infrastructure/containers/README.md)

[다음 주제 · 관측과 통계 해석](../09-observability/README.md)
