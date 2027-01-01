[← AI Infrastructure](../README.md) · [Lab](../../README.md)

# 모델 서빙과 배포

새 모델에 요청을 한 건씩 보냈을 때는 응답이 빨라졌는데, 배포하고 나니 이용자는 오히려 더 오래 기다린다. 왜 그럴까? 서버가 여러 요청을 어떤 순서로 모으는지, 이전 버전과 새 버전이 GPU를 어떻게 나눠 쓰는지에 따라 대기 시간이 달라지기 때문이다. 배포 전에 먼저 요청 한 건이 거치는 길을 그려 본다.

NVIDIA Triton Inference Server 2.x에서 서로 독립적인 이미지 분류 요청을 처리하는 환경을 가정한다. 컨테이너별 지원 백엔드는 [릴리스 호환표](https://github.com/triton-inference-server/server/blob/main/docs/introduction/compatibility.md)를 따른다.

## 요청 한 건이 모델에 도착하기까지

입력 이미지를 텐서로 바꾸는 전처리부터 응답에서 분류명을 해석하는 과정까지가 모델의 입출력 계약이다. 이미지 크기와 자료형이 맞아도 색상 채널 순서나 분류표가 바뀌면 정상 응답에 틀린 결과가 담길 수 있다.

Triton의 [모델 저장소](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_repository.html)에는 모델 이름 아래에 번호가 붙은 버전 디렉터리가 있고, [모델 설정](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html)에는 입력과 출력의 형태, 배치 크기, 실행 인스턴스 구성을 담을 수 있다. 전처리 코드와 분류표의 버전도 함께 기록해야 이전 결과를 재현할 수 있다.

## 더 모아서 실행할까, 동시에 실행할까

[동적 배치](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html)는 호환되는 요청을 모아 한 번에 실행한다. 여러 요청이 실행 비용을 나눠 부담하지만 트래픽이 적으면 묶음이 채워질 때까지 기다리게 된다. `max_queue_delay_microseconds`는 더 큰 배치를 만들려고 추가로 기다리는 시간을 조절한다. 실행할 인스턴스가 모두 바쁠 때의 전체 대기 시간까지 제한하지는 않는다.

같은 GPU에서 인스턴스를 늘리면 한 요청이 쓰지 못하던 연산 자원을 활용할 수 있다. 다만 인스턴스마다 메모리가 필요하고 각자 처리할 배치 크기가 작아질 수 있다. [성능 비교](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/optimization.html)에서는 같은 입력과 도착률을 유지하고 한 번에 한 설정만 바꾼다.

## 교체 중에 느려지면 어디로 돌아갈까

기존 버전과 후보 버전을 별도 서버에 두고 [EXPLICIT 모드](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_management.html)로 필요한 모델을 불러온다고 가정한다. 후보 서버에서 준비 상태와 기준 입력의 결과를 확인한 후 앞단 라우터가 일부 요청부터 전달한다. 두 버전을 동시에 유지할 용량을 배포 전에 확보해야 하는 방식이다.

실패나 재시작 없이 한 구간에서 요청 1,000건을 처리했다고 가정해 보자. [누적 큐 대기 시간](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/metrics.html)이 2,000,000 µs 늘었다면 요청당 평균 대기 시간은 2 ms다. 이 평균만으로 가장 느린 1%의 지연은 알 수 없으니 요청별 기록에서 p99도 비교한다. 후보에서 지연이나 오분류가 허용 범위를 벗어나면 신규 요청을 기존 서버로 돌리고 진행 중인 요청이 끝난 뒤 후보를 내린다.

[다음 · LLM 추론과 KV 캐시](../10-llm-inference/README.md)
