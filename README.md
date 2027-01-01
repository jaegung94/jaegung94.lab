# jaegung94.lab

서버 한 대에서 시작해 서비스 배포와 GPU 클러스터 운영까지, 인프라를 설계하고 장애를 다루는 과정을 기록합니다.

[인프라 운영 사례집](case-studies/README.md)에서 백업 지연, AWS 배포 실패, GPU 용량 산정 등 여섯 가지 상황을 살펴볼 수 있습니다.

| 분야 | 다루는 질문 |
| --- | --- |
| [01 · Traditional Infra](01-traditional-infra/README.md) | 요청이 서버와 네트워크, 디스크를 어떻게 지나고 장애가 나면 데이터는 어떻게 지킬까? |
| [02 · DevOps & Platform](02-devops-platform/README.md) | 여러 팀이 서비스를 자주 배포하면서도 변경의 영향을 어떻게 제한할까? |
| [03 · AI Infrastructure](03-ai-infrastructure/README.md) | GPU를 여러 작업에 나눠 쓰며 학습 처리량과 추론 응답 시간을 어떻게 관리할까? |

각 목차의 **운영 연습**에는 가상의 관측값과 풀이가 있습니다. 먼저 판단을 내려 보고, 근거가 부족한 부분은 연결된 글에서 확인해 보세요.
