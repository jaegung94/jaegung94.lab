[← AI Infrastructure](../README.md) · [Lab](../../README.md)

# GPU 네트워크와 집합 통신

서버를 한 대에서 두 대로 늘렸는데 학습 한 스텝이 더 오래 걸린다면 어디를 봐야 할까? 각 GPU가 계산을 마쳐도 가장 늦게 도착한 프로세스의 기울기를 받아야 다음 스텝으로 넘어갈 수 있다. 그래서 프로세스마다 통신을 시작한 시각과 마친 시각을 나눠 살펴본다.

NCCL 2.32 계열을 쓰는 동기식 데이터 병렬 학습을 다룬다. Ethernet 설정 사례는 Cumulus Linux 5.12를 기준으로 한다.

## GPU 메모리에서 다른 서버까지

집합 통신은 한 그룹의 프로세스가 함께 데이터를 교환하는 연산이다. 참여 프로세스마다 부여한 번호를 랭크라고 한다. AllReduce로 각 랭크의 기울기를 합산하면 모두 같은 합계를 받는다. 랭크 수로 나누면 각자 평균을 이용해 모델을 갱신할 수 있다.

서버 안에서는 NVLink나 PCIe를 쓰고, 서버 사이는 네트워크 어댑터를 거친다. RDMA는 준비된 메모리 영역 사이에서 원격으로 데이터를 전송하는 방식이다. [GPUDirect RDMA](https://docs.nvidia.com/cuda/gpudirect-rdma/index.html)를 지원하는 구성에서는 어댑터가 GPU 메모리에 직접 접근해 호스트 메모리를 거치는 복사를 줄인다. 연결된 PCIe 경로와 드라이버 지원을 함께 확인해야 한다.

InfiniBand는 전용 패브릭에서 RDMA를 지원한다. 기존 Ethernet 환경에서는 [RoCEv2](https://docs.nvidia.com/networking-ethernet-software/cumulus-linux-512/Layer-1-and-Switch-Ports/Quality-of-Service/RDMA-over-Converged-Ethernet-RoCE/)로 UDP/IP 위에 RDMA 트래픽을 실을 수 있다. 이때 ECN과 PFC의 역할을 구분해 두자. ECN은 혼잡을 표시해 송신 속도 조절을 유도하고, PFC는 특정 우선순위의 전송을 잠시 멈춘다. PFC를 쓰는 구성에서는 한 포트의 정지가 이웃 장비까지 번질 수 있어 스위치별 정지 시간도 조사한다.

## 대역폭 숫자를 읽는 법

[nccl-tests의 계산식](https://github.com/NVIDIA/nccl-tests/blob/master/doc/PERFORMANCE.md)에서 `algbw`는 랭크당 입력 크기를 소요 시간으로 나눈 값이다. 참여자가 `n`개인 AllReduce에는 `busbw = algbw × 2(n−1)/n`을 적용한다. 데이터를 나눠 합치는 단계와 그 결과를 다시 모으는 단계의 통신량을 반영한 환산값이다. 스위치 한 포트에서 직접 관측한 값과는 의미가 다르다.

## 지연이 처음 나타난 구간 찾기

1. 노드 간 시계 오차를 확인한 뒤 랭크별 기록을 시간순으로 맞춰 본다. 한 랭크만 늦게 진입했다면 그 직전의 입력 대기나 계산 시간을 확인한다.
2. 진입 시각이 비슷하면 노드 내부와 노드 간 결과를 메시지 크기별로 나눈다. 작은 메시지는 지연에, 큰 메시지는 지속 대역폭에 민감하다.
3. 노드 간 구간만 악화됐다면 [NCCL이 선택한 인터페이스](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/troubleshooting/networking_troubleshooting.html)와 포트 오류, 혼잡 기록을 대조한다. 특정 경로가 의심되면 해당 노드를 제외한 정상 그룹에서 체크포인트를 복원하고 같은 크기의 통신 기록과 비교한다.

[다음 · 학습 데이터와 체크포인트 저장](../05-ai-storage/README.md)
