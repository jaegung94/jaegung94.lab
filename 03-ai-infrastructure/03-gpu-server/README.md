[← AI Infrastructure](../README.md) · [Lab](../../README.md)

# GPU 서버 구성과 장애 진단

GPU를 한 장씩 시험했을 때는 멀쩡하던 서버가 여러 장을 묶으면 느려질 수 있다. 이럴 때는 서버 사양표에서 놓치기 쉬운 정보를 찾아본다. GPU끼리 어떤 길로 연결돼 있을까? 입력을 읽는 CPU와 외부로 데이터를 보내는 네트워크 카드는 각각 어느 GPU와 가까울까?

Linux 물리 서버에서 NVIDIA 데이터센터 GPU와 CUDA 12.x를 사용하는 환경을 가정한다. 장비마다 지원하는 진단 항목과 전력 한계가 다르다.

## 서버 한 대의 지도를 그리는 법

먼저 [`nvidia-smi topo -m`의 출력 예시](https://docs.nvidia.com/deploy/nvidia-smi/index.html)를 본다. 행과 열이 만나는 칸은 두 장치 사이의 경로를 보여 준다. `NV#`는 묶인 NVLink의 수를, `PIX`는 PCIe 스위치를 한 개 거치는 연결을 나타낸다. CPU 및 메모리 친화도 열은 어느 NUMA 영역이 GPU와 가까운지 알려 준다. NUMA 서버에서는 CPU가 데이터를 읽어 오는 메모리의 위치에 따라 접근 비용이 달라진다.

서로 자주 통신하는 작업은 직접 연결된 GPU 한 쌍에 배치해 보자. 데이터를 공급하는 프로세스도 해당 GPU와 가까운 CPU와 메모리를 쓰도록 맞춘다. 물리적으로 연결돼 있어도 드라이버와 플랫폼 설정에 따라 [GPU 간 직접 메모리 접근](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/troubleshooting/gpu_troubleshooting.html)이 제한될 수 있다. 여러 작업이 하나의 PCIe 상위 링크를 공유한다면 장치별 단독 시험의 합보다 실제 동시 처리량이 낮아질 수 있다.

## 증설 전에 남길 기준선

- 장비별로 GPU UUID, PCI 주소, 펌웨어와 호스트 드라이버, 컨테이너 이미지 버전을 연결해 기록한다. 재부팅 뒤에도 같은 장치의 이력을 찾기 위해서다.
- 이미지 변경 전에는 [CUDA 호환 조건](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html)을 확인한다. 동일 계열에서 지원되는 조합도 새 드라이버 기능이나 PTX 실시간 컴파일이 필요한 코드에는 제약이 있다.
- 랙의 전원과 냉각 용량은 GPU 외에 CPU, 팬, 디스크까지 포함해 계산한다. 동시 부하에서 전력 제한과 온도에 따른 클럭 하락이 나타나는지도 기록한다.

## 작업을 옮길지 장비를 격리할지

커널 로그에 [Xid 오류](https://docs.nvidia.com/deploy/xid-errors/index.html)가 남았다면 발생 시간, PCI 주소, 당시 작업을 한 줄로 묶어 본다. 같은 이미지가 여러 서버에서 동일하게 실패했는지, 다른 작업도 한 장치에서 반복 실패했는지에 따라 조사 대상이 달라진다.

장치 이상이 의심되는 노드는 새 배정을 막고 영향받은 작업을 정상 노드에서 재개한다. 기존 작업을 비운 뒤 오류 코드별 권고와 [DCGM 진단](https://docs.nvidia.com/datacenter/dcgm/latest/user-guide/dcgm-diagnostics.html) 결과를 대조한다. 복귀 전에는 단일 GPU 계산과 여러 GPU 통신을 따로 비교해야 한쪽의 성능 저하를 놓치지 않는다.

[다음 · GPU 네트워크와 집합 통신](../04-gpu-networking/README.md)
