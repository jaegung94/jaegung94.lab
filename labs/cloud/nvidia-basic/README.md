[jaegung94.lab](../../../README.md) / [클라우드와 자동화](../README.md)

# NVIDIA GPU

> **첫 질문**　[GPU 사용률과 메모리 점유율을 어디서 볼까?](docs/02-nvidia-smi/nvidia-smi-basics.md)

AWS NVIDIA GPU 인스턴스 운영을 위한 드라이버, `nvidia-smi`, DCGM, CloudWatch 연동, 장애 대응 지식 베이스입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | NVIDIA 드라이버, CUDA, DCGM, SMI, 모니터링, 트러블슈팅 문서 |
| [ops/](ops/README.md) | GPU 헬스체크와 CloudWatch metric publish 스크립트 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 학습 흐름

1. [docs/01-driver/](docs/01-driver/README.md)에서 드라이버 설치와 버전 관리 학습
2. [docs/02-nvidia-smi/](docs/02-nvidia-smi/README.md)에서 `nvidia-smi` 조회, 모니터링, reset 절차 학습
3. [docs/04-dcgm/](docs/04-dcgm/README.md), [docs/05-monitoring/](docs/05-monitoring/README.md)에서 DCGM과 Prometheus/CloudWatch 연동 학습
4. [docs/06-troubleshooting/](docs/06-troubleshooting/README.md)에서 Xid, driver crash, AWS host replacement 대응 확인
5. [ops/scripts/](ops/scripts/)에서 운영 자동화 스크립트 확인
