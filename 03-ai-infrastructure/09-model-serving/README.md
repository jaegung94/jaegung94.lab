[← AI Infrastructure](../README.md) · [운영 방법론](../METHODS.md) · [실습실](../../labs/README.md) · [Lab](../../README.md)

# 모델 서빙과 배포

새 모델에 요청을 한 건씩 보냈을 때는 응답이 빨라졌는데, 배포하고 나니 이용자는 오히려 더 오래 기다린다. 왜 그럴까? 서버가 여러 요청을 어떤 순서로 모으는지, 이전 버전과 새 버전이 GPU를 어떻게 나눠 쓰는지에 따라 대기 시간이 달라지기 때문이다. 배포 전에 먼저 요청 한 건이 거치는 길을 그려 본다.

NVIDIA Triton Inference Server 2.x에서 서로 독립적인 이미지 분류 요청을 처리하는 환경을 가정한다. 컨테이너별 지원 백엔드는 [릴리스 호환표](https://github.com/triton-inference-server/server/blob/main/docs/introduction/compatibility.md)를 따른다.

## 요청 한 건이 모델에 도착하기까지

입력 이미지를 텐서로 바꾸는 전처리부터 응답에서 분류명을 해석하는 과정까지가 모델의 입출력 계약이다. 이미지 크기와 자료형이 맞아도 색상 채널 순서나 분류표가 바뀌면 정상 응답에 틀린 결과가 담길 수 있다.

Triton의 [모델 저장소](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_repository.html)에는 모델 이름 아래에 번호가 붙은 버전 디렉터리가 있고, [모델 설정](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html)에는 입력과 출력의 형태, 배치 크기, 실행 인스턴스 구성을 담을 수 있다. 전처리 코드와 분류표의 버전도 함께 기록해야 이전 결과를 재현할 수 있다.

### 같은 모델의 배치 차원을 두 번 붙인 경우

이미지를 받아 품목을 분류하는 모델이 채널 세 개, 가로와 세로 각각 224픽셀인 FP32 입력을 받는다고 하자. [Triton의 입력 차원 규칙](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_configuration.html)에서 배치 처리를 지원하는 일반적인 모델이라면 `max_batch_size`를 8로 두고 개별 입력의 `dims`는 `[3, 224, 224]`로 둔다. 이미지 두 장을 묶은 실제 텐서 모양은 `[2, 3, 224, 224]`다. 반대로 배치 기능을 쓰지 않는 `max_batch_size = 0` 설정은 모델이 받는 전체 모양을 직접 지정한다.

모델을 변환한 뒤 배치 차원을 포함한 모양을 그대로 개별 입력의 크기로 적으면 서버가 해석하는 차원이 한 개 더 늘어날 수 있다. 이때는 실행 인스턴스를 늘려도 요청이 통과하지 않는다. 먼저 모델이 내보낸 입력 이름과 자료형, 배치 축, 서버 설정, 클라이언트가 실제 직렬화한 모양을 차례로 대조한다.

모양이 맞아도 픽셀을 정규화한 범위나 색상 순서가 달라질 수 있다. 배포 전에는 같은 이미지 한 장을 단독으로 분류한 결과와 서로 다른 이미지 사이에 넣어 분류한 결과를 비교한다. 단독 결과만 맞는다면 배치 축을 해석하는 방식과 결과를 원래 요청 순서로 돌리는 코드를 살핀다. 모든 요청에서 일관되게 다른 분류가 나온다면 [전처리와 분류표의 버전](../11-mlops/README.md)이 기준 조합과 일치하는지 확인한다.

### 이미지 한 장을 보내는 데 드는 비용

가정한 입력은 한 장당 `3 × 224 × 224 × 4 = 602,112바이트`를 쓴다. 클라이언트에서 FP32로 변환해 초당 500장을 전송하면 본문만 약 301 MB/s다. 십진 단위로 약 2.41 Gbit/s이며 전송 헤더와 재시도는 빠져 있다. 서버에서 압축 이미지를 풀도록 바꾸면 네트워크 양은 줄 수 있지만 그만큼 서버 CPU와 메모리에 여유가 있어야 한다.

[앞단 프록시](../../01-traditional-infra/07-web-was/README.md)에 도착한 시각과 모델 서버에 접수된 시각의 간격이 늘면서 실행 시간은 그대로인 상황을 생각해 보자. 요청 본문 크기, 프록시에서 버퍼를 모은 시간, 디코딩 작업자의 실행 대기를 순서대로 확인한다. GPU가 한가해 보여도 입력이 도착하지 않는 구간이라면 GPU를 늘려 얻을 수 있는 이득은 작다.

## 더 모아서 실행할까, 동시에 실행할까

[동적 배치](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html)는 호환되는 요청을 모아 한 번에 실행한다. 여러 요청이 실행 비용을 나눠 부담하지만 트래픽이 적으면 묶음이 채워질 때까지 기다리게 된다. `max_queue_delay_microseconds`는 더 큰 배치를 만들려고 추가로 기다리는 시간을 조절한다. 실행할 인스턴스가 모두 바쁠 때의 전체 대기 시간까지 제한하지는 않는다.

같은 GPU에서 인스턴스를 늘리면 한 요청이 쓰지 못하던 연산 자원을 활용할 수 있다. 다만 인스턴스마다 메모리가 필요하고 각자 처리할 배치 크기가 작아질 수 있다. [성능 비교](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/optimization.html)에서는 같은 입력과 도착률을 유지하고 한 번에 한 설정만 바꾼다.

### 요청 수, 이미지 수, 실행 횟수를 구분한다

[서버 지표](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/metrics.html)를 읽을 때 요청 한 건이 모델 실행 한 번에 대응한다고 가정하기 쉽다. 같은 서버와 모델 버전에서 얻은 가상의 구간 증가량을 보자. 도중에 인스턴스 재시작은 없고 모든 요청이 성공했으며 응답 캐시와 다른 모델 호출은 없다고 가정한다.

| 측정한 항목 | 구간 증가량 | 의미 |
| --- | ---: | --- |
| `nv_inference_request_success` | 100 | 성공한 요청 수 |
| `nv_inference_count` | 240 | 모델이 처리한 개별 입력 수 |
| `nv_inference_exec_count` | 40 | 백엔드가 배치를 실행한 횟수 |

클라이언트 요청당 평균 2.4장, 백엔드 실행당 평균 6장이다. 복제본을 늘린 뒤 같은 240장을 80번에 나눠 실행했다면 평균은 3장으로 줄었다. 요청이 여러 서버로 흩어져 배치가 덜 찼을 수 있다. 이때 실행 횟수가 늘었다는 사실만으로 응답이 느려졌다고 판단할 수는 없다. 각 서버의 큐 대기가 더 크게 줄었다면 사용자에게는 유리한 변화다.

응답 캐시를 켠 환경에서는 캐시로 처리한 요청이 모델의 추론 건수와 실행 횟수에 들어가지 않는다. 캐시 적중률이 다른 두 그룹의 성공 요청당 실행 비용을 비교하면 모델의 효과와 캐시 효과가 뒤섞인다. 길이가 같은 관측 구간에서 캐시 적중, 실제 실행, 실패와 시간 초과를 따로 집계한다.

### 과부하를 어떻게 재현할까

[Perf Analyzer의 부하 방식](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/perf_analyzer/docs/inference_load_modes.html)에는 일정한 동시 요청 수를 유지하는 방식과 초당 보낼 요청 수를 정하는 방식이 있다. 전자는 응답이 늦어지면 다음 요청도 늦게 보내므로 서버가 느려져도 외부에서 같은 속도로 들어오는 트래픽의 영향을 과소평가할 수 있다. 후자는 실제 전송률이 목표치에 도달했는지 부하를 보내는 쪽도 확인해야 한다.

앞단에 초당 120건이 들어오고 서버가 같은 입력 분포에서 초당 100건씩 처리한다면, 거절이나 취소가 없을 때 30초 뒤에는 600건이 추가로 쌓인다. 밀린 동안 대기 한도를 늘리면 더 오래된 요청까지 붙들게 된다. [동적 배치의 큐 정책](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html)에서 보관할 요청 수와 기다릴 수 있는 시간을 따로 정하고 응답 기한이 지난 요청을 다시 보내는 클라이언트가 부하를 키우는지도 본다.

복제본이 불어나기까지의 시간도 대기열 계산에 넣는다. 위 상태에서 추가 서버가 30초 뒤 준비되고 이후 합계 처리량이 초당 150건이 된다면 새 요청 120건을 처리하는 동안 남는 여유는 초당 30건이다. 이미 쌓인 600건을 비우려면 그때부터도 20초가 더 필요하다. 요청이 사라지지 않는다는 가정이므로 실제 환경에서는 그 전에 취소됐거나 기한을 넘긴 비율을 함께 확인해야 한다.

## 교체 중에 느려지면 어디로 돌아갈까

기존 버전과 후보 버전을 별도 서버에 두고 [EXPLICIT 모드](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/model_management.html)로 필요한 모델을 불러온다고 가정한다. 후보 서버에서 준비 상태와 기준 입력의 결과를 확인한 후 앞단 라우터가 일부 요청부터 전달한다. 두 버전을 동시에 유지할 용량을 배포 전에 확보해야 하는 방식이다.

실패나 재시작 없이 한 구간에서 요청 1,000건을 처리했다고 가정해 보자. [누적 큐 대기 시간](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/metrics.html)이 2,000,000 µs 늘었다면 요청당 평균 대기 시간은 2 ms다. 이 평균만으로 가장 느린 1%의 지연은 알 수 없으니 요청별 기록에서 p99도 비교한다. 후보에서 지연이나 오분류가 허용 범위를 벗어나면 신규 요청을 기존 서버로 돌리고 진행 중인 요청이 끝난 뒤 후보를 내린다.

후보의 평가를 끝낼 때는 요청이 뜸한 시간과 몰리는 시간을 나눈다. 첫 요청에만 모델 초기화 비용이 붙는다면 준비가 끝난 뒤의 결과와 따로 기록한다. 이전 버전에서 이미 처리 중이던 요청을 후보의 성공 건수로 섞지 않도록 실제 실행한 모델 버전을 기준으로 묶는다. [배포 자동화](../../02-devops-platform/07-ci-cd/README.md)는 이 기록을 확인할 수 없거나 같은 입력에서 출력 허용 오차를 넘겼을 때 다음 비율로 넘어가지 않도록 설계한다.

[다음 · LLM 추론과 KV 캐시](../10-llm-inference/README.md)
