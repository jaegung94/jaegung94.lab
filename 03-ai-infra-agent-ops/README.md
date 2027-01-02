[← Lab](../README.md) · [이전 분야 · DevOps · SRE · Platform](../02-devops-sre-platform/README.md)

# AI Infra · Agent Ops

## AI Infra · Agent Ops 운영 방법론

| 구분 | 운영 방식 | 관련 문서 |
| --- | --- | --- |
| GPU 배치 | 작업에 필요한 메모리와 장치 간 연결 속도를 기준으로 GPU를 묶는다. 장비가 고장 나면 다른 서버로 작업을 옮길 수 있는지도 확인한다. | [물리 서버](../01-traditional-infra/README.md) · [GPU 클러스터 스케줄링](07-cluster-scheduling/README.md) |
| 조직과 역할 | 데이터 담당자는 학습 자료의 출처와 버전을 관리한다. 모델 담당자는 서비스팀과 품질 기준을 정하고, 인프라 담당자는 GPU 배정과 장비 복구를 맡는다. | [세 분야의 조직과 운영 문화](../TEAMS.md) |
| 학습과 추론 | 학습은 저장한 상태를 복원해 어느 단계부터 이어 갈 수 있는지 확인한다. 추론은 응답 시간과 품질 기준을 모두 충족한 답변 수로 평가한다. | [GPU 용량과 성능 판단](METHODS.md) |
| 모델 배포와 복구 | 모델과 입력 처리 방식, 결과를 해석하는 규칙의 버전을 함께 기록한다. 같은 입력으로 결과를 비교해 되돌릴 범위를 정한다. | [MLOps와 모델 버전 관리](11-mlops/README.md) |
| 운영 보조 에이전트 | 읽기 전용 봇은 변경 이력과 경보를 대조해 확인한 사실과 부족한 근거를 구분한다. 실행 도구를 연결한 에이전트는 승인 조건과 권한을 확인하고 작업 뒤 결과를 검증한다. | [AI를 활용한 인프라 운영](15-ai-for-operations/README.md) · [에이전트의 변경 실행과 복구](15-ai-for-operations/AGENT-CHANGE-MANAGEMENT.md) |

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

[처음부터 읽기](01-ai-fundamentals/README.md) · [서버의 자원 배치 다시 보기](../01-traditional-infra/06-virtualization/README.md) · [Lab 처음으로](../README.md)
