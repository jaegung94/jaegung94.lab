[jaegung94.lab](../../../README.md) / [클라우드와 자동화](../README.md)

# AWS

> **첫 질문**　[VPC의 주소 범위와 서브넷 크기는 어떻게 정할까?](docs/network/vpc-subnet-design.md)

AWS 운영 경험을 바탕으로 EC2, EKS, 네트워크, 보안, 비용, 관측, 자동화 예제를 정리한 개인 지식 베이스입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | AWS 서비스별 지식 문서, 에이전트, 작성 규칙, 템플릿 |
| [ops/](ops/README.md) | AWS CLI 스크립트, boto3 SDK 예제, Lambda 함수 예제 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 학습 흐름

1. [docs/README.md](docs/README.md)에서 서비스별 문서 위치 확인
2. [docs/ec2/](docs/ec2/README.md), [docs/eks/](docs/eks/README.md), [docs/network/](docs/network/README.md), [docs/security/](docs/security/README.md) 순서로 핵심 운영 문서 학습
3. [ops/cli/](ops/cli/README.md)와 [ops/sdk/](ops/sdk/README.md)에서 조회/진단 자동화 예제 확인
4. [ops/lambda/](ops/lambda/README.md)에서 운영 자동화 함수 예제 확인
