[← Lab](../README.md) · [이전 분야 · DevOps · SRE · Platform](../02-devops-sre-platform/README.md)

# AI Infra · Agent Ops

같은 그래픽 처리 장치(GPU)를 더 사 달라는 두 팀이 있다. 한 팀은 내일까지 모델 학습을 끝내야 한다. 다른 팀은 사용자가 첫 답을 너무 오래 기다린다고 한다. 먼저 늦어진 시간을 어디서부터 잴지 정해 보자. 아래 운영 상황과 수치는 가상 예시다.

**GPU를 운영한다면** [물리 서버](../01-traditional-infra/README.md) 위에서 모델을 만드는 학습과, 만든 모델로 답을 구하는 추론이 어떻게 자원을 나눠 쓰는지 살펴본다.

**기존 운영에 AI를 쓰려면** [15장](15-ai-for-operations/README.md)부터 읽어도 좋다. [DevOps · SRE · Platform](../02-devops-sre-platform/README.md)의 변경 계획, 경보, 비용 보고서를 봇이 어디까지 읽고 요약해도 되는지 다룬다.

## AI Infra · Agent Ops 운영 방법론

[GPU가 바쁠 때 무엇을 더 살지 결정하는 법](METHODS.md)에서 배치 가능한 장치 묶음, 중단 뒤 되풀이할 학습량, 기한을 지킨 답변 수를 비교한다. 같은 자원을 운영 보조 봇에도 쓴다면 [사건의 근거와 모델의 권한](15-ai-for-operations/README.md)을 별도로 검토한다.

[세 분야의 조직과 운영 문화](../TEAMS.md)에서는 사진 검색 품질이 떨어진 순간부터 데이터·모델 담당자와 인프라팀이 어떻게 원인을 좁혀 가는지 따라간다.

## 계산을 장비에 맞추기

| 글 | 핵심 질문 |
| --- | --- |
| [01 · 학습과 추론의 계산 구조](01-ai-fundamentals/README.md) | 같은 모델이라도 학습할 때와 응답할 때 필요한 자원이 왜 다를까? |
| [02 · GPU의 연산과 메모리](02-gpu-architecture/README.md) | 연산량과 데이터 이동량 중 무엇이 성능을 제한할까? |
| [03 · GPU 서버 구성과 장애 진단](03-gpu-server/README.md) | CPU와 GPU, 네트워크 카드가 어떤 경로로 연결돼 있을까? |
| [04 · GPU 네트워크와 집합 통신](04-gpu-networking/README.md) | GPU 사이의 데이터 교환은 어디에서 느려질까? |
| [05 · 학습 데이터와 체크포인트 저장](05-ai-storage/README.md) | 입력을 제때 공급하고 완전한 저장본을 어떻게 구별할까? |

## 여러 작업에 자원 배분하기

| 글 | 핵심 질문 |
| --- | --- |
| [06 · Kubernetes의 GPU 할당](06-gpu-kubernetes/README.md) | 장치가 Pod에 노출되기까지 어떤 단계를 거칠까? |
| [07 · GPU 클러스터 스케줄링](07-cluster-scheduling/README.md) | 빈 GPU가 많은데 큰 작업이 대기하는 이유는 무엇일까? |
| [08 · 분산 학습과 병렬화](08-distributed-training/README.md) | 모델과 데이터를 어떻게 나누면 통신 비용을 감당할 수 있을까? |
| [09 · 모델 서빙과 배포](09-model-serving/README.md) | 대기 시간과 처리량을 함께 보며 새 모델을 어떻게 배포할까? |
| [10 · LLM 추론과 KV 캐시](10-llm-inference/README.md) | 입력 길이와 동시 요청 수가 GPU 메모리에 어떤 영향을 줄까? |

## 모델과 클러스터 운영하기

| 글 | 핵심 질문 |
| --- | --- |
| [11 · MLOps와 모델 버전 관리](11-mlops/README.md) | 이전 결과를 재현하려면 가중치와 함께 무엇을 보관해야 할까? |
| [12 · AI 서비스와 학습 작업 관측](12-ai-observability/README.md) | 첫 응답 지연과 출력 중의 끊김을 어떻게 구분할까? |
| [13 · 모델 반입과 실행 환경 격리](13-ai-security/README.md) | 외부 모델을 여는 코드에 어떤 권한이 필요할까? |
| [14 · GPU 클러스터 장애와 작업 복구](14-ai-operations/README.md) | 작업이 재개되는 시각과 손실을 만회하는 시각은 얼마나 다를까? |

## 기존 DevOps 업무에 AI 적용하기

| 글 | 핵심 질문 |
| --- | --- |
| [15 · AI를 활용한 인프라 운영](15-ai-for-operations/README.md) | 근거를 비교하는 일과 사람이 승인해야 하는 일을 어디서 나눌까? |

읽기 전용 봇을 가정한 사례다. Orca를 실제로 연결하거나 성과를 측정한 기록은 없다.

[변경 계획 검토](15-ai-for-operations/README.md#인프라-변경-검토) · [장애 대응](15-ai-for-operations/README.md#장애-대응) · [CI/CD](15-ai-for-operations/README.md#배포-파이프라인) · [관측성과 SLO](15-ai-for-operations/README.md#관측성과-서비스-수준) · [비용과 용량](15-ai-for-operations/README.md#비용과-용량) · [도입 전 평가](15-ai-for-operations/README.md#도입-전에-무엇을-시험할까)

## 운영 연습

[학습의 대기 시간 분해](../labs/03-training/README.md) · 통신과 연산이 겹칠 때 어떤 작업을 줄일지 결정한다.

[운영 봇 게시 판단](../labs/04-ops-review/README.md) · 수정 번호와 권한이 바뀌는 가상 사건에서 요약을 검토한다.

[처음부터 읽기](01-ai-fundamentals/README.md) · [서버의 자원 배치 다시 보기](../01-traditional-infra/06-virtualization/README.md) · [Lab 처음으로](../README.md)
