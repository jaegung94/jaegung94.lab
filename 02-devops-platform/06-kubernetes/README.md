[← DevOps & Platform](../README.md) · [Lab](../../README.md)

# Kubernetes 배치와 롤링 업데이트

배포 직전에는 노드의 CPU 그래프가 한산했는데 새 Pod가 한참 동안 Pending에 머무는 일이 있다. 이때 클러스터 평균 사용률만 들여다보면 이유를 찾기 어렵다. 스케줄러가 볼 때는 새 Pod 한 개가 들어갈 자리를 특정 노드에 통째로 확보할 수 있어야 한다. 롤링 업데이트 계획도 이 작은 단위에서 출발한다.

Kubernetes의 `apps/v1` Deployment와 `policy/v1` PodDisruptionBudget을 사용하는 무상태 서비스를 다룬다. 아래 계산은 일반 컨테이너 한 개가 있는 Pod를 기준으로 한다.

## 평균에 가려진 빈자리

스케줄러는 [리소스 요청량](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)을 바탕으로 노드에 Pod가 들어갈 수 있는지 판단한다. CPU 요청량이 1코어인 Pod가 있고, 후보 노드 세 대의 할당 가능량에서 기존 요청량을 빼면 각각 0.6코어씩 남는다고 하자. 합계는 1.8코어지만 어느 노드도 이 Pod를 받을 수 없다. 메모리와 배치 제약도 같은 노드에서 함께 만족해야 한다.

요청량을 낮추면 빈자리를 찾기는 쉬워진다. 여러 Pod가 동시에 바빠지면 CPU 경합과 메모리 압박이 커질 수 있다. 실제 피크 시간의 사용량과 응답 지연을 비교한 뒤 요청량을 조정하거나 더 큰 노드를 선택한다.

## 기존 버전을 언제 줄일까

[롤링 업데이트](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)에서 목표 복제본을 8개, `maxSurge`를 2, `maxUnavailable`을 0으로 설정했다고 하자. 새 Pod를 두 개까지 추가로 만들 수 있고 사용 가능한 복제본을 여덟 개로 유지하는 방향으로 교체한다. 종료 중인 Pod가 자원을 계속 쓸 수 있어 실제 순간 사용량이 열 개분을 넘을 수도 있다.

새 Pod가 모두 자리를 기다리면 기존 Pod도 쉽게 줄일 수 없다. 여유 노드를 준비하는 비용과 교체 중 일부 용량 감소를 허용할 때의 지연 위험을 비교한다. [중단 예산](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)은 노드 점검처럼 Eviction API를 이용하는 자발적 중단에 적용한다. Deployment 자체의 교체 폭은 업데이트 전략에서 정한다.

## 배포 정체를 읽는 순서

1. `PodScheduled=False`라면 이벤트에서 부족한 자원과 배치 제약을 확인한다. 노드별 잔여 요청량을 다시 계산한다.
2. 배치는 됐지만 `Ready=False`라면 [Pod 상태와 준비 검사](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)를 읽는다. 이미지 준비, 애플리케이션 초기화, 의존 서비스 연결 중 어디서 지연되는지 구분한다.
3. 진행 기한을 초과해도 Deployment가 자동으로 이전 버전을 복원하지는 않는다. 새 버전 결함이라면 정상 템플릿으로 되돌리고, 사용 가능한 복제본 수와 실제 요청 성공률을 함께 확인한다.

[다음 · CI/CD와 점진 배포](../07-ci-cd/README.md)
