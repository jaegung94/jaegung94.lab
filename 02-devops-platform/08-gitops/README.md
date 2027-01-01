[← DevOps & Platform](../README.md) · [Lab](../../README.md)

# GitOps와 상태 조정

장애 중에 복제본 수를 늘려 겨우 지연을 낮췄는데 잠시 뒤 원래 숫자로 돌아간다. 운영자가 수정한 값과 자동화가 유지하려는 값이 다르면 둘 다 의도대로 움직여도 이런 일이 생긴다. GitOps를 도입할 때 맨 먼저 정할 것은 각 설정을 최종적으로 결정할 주체다.

여기서는 Argo CD 2.14의 독립적인 Application이 한 Git 저장소에서 Kubernetes 매니페스트를 읽는 구성을 다룬다. 상위 ApplicationSet이 관리하는 설정은 상위 선언까지 추적해야 한다.

## 같은 리비전을 계속 비교하는 이유

[GitOps 원칙](https://opengitops.dev/)에 따르면 에이전트는 버전이 기록된 목표 상태를 가져와 실제 상태와 지속적으로 비교한다. Argo CD는 매니페스트를 렌더링하고 클러스터에서 읽은 값과 대조한다. 차이가 있으면 `OutOfSync`로 표시하고 정책에 따라 동기화를 시도한다.

| 관찰한 현상 | 먼저 살펴볼 설정 |
| --- | --- |
| 새 커밋이 없는데 수동 수정이 사라졌다 | 자동 동기화와 `selfHeal` |
| Git에서 빠진 리소스가 클러스터에 남았다 | 자동 정리 옵션 `prune`과 개별 리소스 보호 설정 |
| `Synced`인데 새 버전이 요청을 못 받는다 | [리소스 건강 상태](https://argo-cd.readthedocs.io/en/release-2.14/operator-manual/health/), 준비 검사와 실제 요청 경로 |

[자동 동기화](https://argo-cd.readthedocs.io/en/release-2.14/user-guide/auto_sync/)에서 `selfHeal`은 클러스터 쪽 변경에도 다시 동기화를 시도하도록 한다. 반면 같은 리비전과 매개변수로 실패한 동기화가 무한히 반복되리라 기대하면 안 된다. 마지막 작업의 오류와 재시도 정책을 확인한다.

## 복제본의 주인은 누구인가

부하에 따라 HPA가 복제본 수를 결정한다면 고정된 `spec.replicas` 선언과 충돌할 수 있다. 먼저 고정값을 계속 선언할 필요가 있는지 검토한다. 기존 리소스에서 필드를 제외해야 한다면 [비교 예외](https://argo-cd.readthedocs.io/en/release-2.14/user-guide/diffing/)를 해당 대상과 필드로 좁힌다. `ignoreDifferences`만 설정하면 비교 화면에서는 차이가 사라져도 동기화 때 원하는 값이 적용될 수 있다.

[`RespectIgnoreDifferences=true`](https://argo-cd.readthedocs.io/en/release-2.14/user-guide/sync-options/)는 이미 존재하는 리소스를 동기화할 때도 예외를 반영한다. 최초 생성 때는 비교할 기존 값이 없으므로 초기 복제본 수와 자동 확장이 시작될 때까지의 용량을 따로 확인한다.

## 수동 복구를 마무리하는 방법

긴급 변경을 했다면 유지할 값과 만료 시각을 기록한다. 여러 클러스터가 같은 경로를 본다면 커밋 하나가 영향을 줄 대상부터 추린다. 임시 증설이 필요했던 환경에만 수정안을 반영하고 해당 리비전의 동기화, 실제 복제본 수, 요청 지연을 순서대로 확인한다. 중단했던 자동 조정을 재개한 뒤 한 번 더 대조해야 같은 장애가 반복되는지 알 수 있다.

[다음 · 서비스 네트워크와 트래픽 전환](../09-networking/README.md)
