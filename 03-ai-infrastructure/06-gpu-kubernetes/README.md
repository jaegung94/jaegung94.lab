[← AI Infrastructure](../README.md) · [Lab](../../README.md)

# Kubernetes의 GPU 할당

서버에서 GPU가 보이는데 Pod는 계속 대기하는 일이 있다. GPU를 발견하는 주체와 배정을 결정하는 주체가 다르기 때문이다. 장치 하나가 Kubernetes의 자원 목록에 올라가고 컨테이너 안에 나타나기까지의 과정을 알면 어느 단계에서 멈췄는지 파악하기 쉽다.

Kubernetes 1.31의 확장 리소스와 NVIDIA Device Plugin을 사용하는 Linux 노드를 가정한다. 동적 자원 할당(DRA)과 시간 분할 공유는 제외한다.

## 노드에서 컨테이너까지 이어지는 세 단계

1. 호스트 드라이버가 장치를 인식한다. [NVIDIA GPU Operator](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/overview.html)를 쓰면 드라이버와 Container Toolkit, Device Plugin, 모니터링 구성 요소의 배포를 관리할 수 있다. 노드 이미지에 드라이버를 미리 넣는 환경에서는 어느 쪽에서 드라이버를 갱신할지 정해 둔다.
2. [Device Plugin](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/device-plugins/)이 kubelet에 등록하고 장치 목록과 상태를 알려 준다. kubelet은 노드의 자원 정보를 갱신한다. 스케줄러는 이 수량과 이미 배정한 Pod의 요청량, 노드 선택 조건을 함께 평가한다.
3. 노드가 정해지면 kubelet이 사용할 장치를 골라 플러그인에 할당을 요청한다. 컨테이너 런타임은 전달받은 정보를 이용해 해당 장치에 접근할 수 있도록 환경을 구성한다.

## 한 개를 요청하면 무엇을 받게 될까

[GPU 요청 규칙](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/)에 따르면 컨테이너의 `limits`에 `nvidia.com/gpu: 1`만 적으면 요청량도 1로 잡힌다. `requests`를 함께 쓰면 두 값이 같아야 한다. 여기서 1은 장치 수를 뜻한다. 필요한 메모리 용량이나 GPU 모델까지 지정하려면 별도 조건이 필요하다.

전용 GPU 노드와 분할 노드를 섞으면 같은 숫자도 다르게 해석될 수 있다. [MIG의 mixed 전략](https://docs.nvidia.com/datacenter/cloud-native/kubernetes/latest/index.html)은 분할 프로파일마다 별도 리소스 이름을 노출한다. 작업 크기에 맞춰 작은 단위를 제공할 수 있지만 특정 프로파일만 남아 다른 크기의 요청을 받지 못할 수 있다. 대기열을 리소스 이름별로 집계하는 이유다.

## 배정 실패와 실행 실패 구분하기

GPU 네 장이 달린 노드에서 `Capacity`가 4, `Allocatable`이 3이고 이미 배정된 요청량의 합이 3이라고 가정해 보자. 새 요청에 쓸 수 있는 GPU는 0장이다. 플러그인이 장치 하나를 비정상으로 보고했는지 확인한다. 이미 그 장치를 쓰던 Pod의 정상 동작까지 보장되지는 않는다.

Pod에 노드가 지정됐다면 컨테이너 생성 이벤트와 런타임 로그로 넘어간다. 장애 노드의 신규 배정을 막고 영향받은 작업만 정상 노드에서 재개한다. 복귀 조건에는 자원 수량 회복과 컨테이너 내부의 장치 접근 확인을 모두 넣는다.

[다음 · GPU 클러스터 스케줄링](../07-cluster-scheduling/README.md)
