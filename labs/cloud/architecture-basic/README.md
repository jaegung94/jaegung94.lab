[jaegung94.lab](../../../README.md) / [클라우드와 자동화](../README.md)

# AWS 아키텍처

> **첫 질문**　[서비스와 환경별로 계정을 어디까지 나눌까?](docs/01-guides/03-account-strategy.md)

AWS 엔터프라이즈 멀티 계정 환경의 아키텍처 설계 전략을 정리한 지식 베이스입니다.

## 시작하기

- [문서 목차](docs/README.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | 랜딩존, OU, 계정, 네트워크, 보안, 비용, 관측, DR, EKS 전략 문서 |
| [ops/](ops/README.md) | 향후 아키텍처 검증 스크립트와 운영 자산 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 학습 흐름

1. [01-landing-zone.md](docs/01-guides/01-landing-zone.md)에서 전체 Landing Zone 전략 확인
2. [02-ou-strategy.md](docs/01-guides/02-ou-strategy.md), [03-account-strategy.md](docs/01-guides/03-account-strategy.md)로 조직/계정 구조 학습
3. [04-vpc-subnet.md](docs/01-guides/04-vpc-subnet.md)부터 네트워크, 보안, 비용, 관측, DR 전략을 순서대로 학습
4. [18-eks.md](docs/01-guides/18-eks.md)에서 EKS 플랫폼 전략 확인
5. [21-cdn-edge-architecture.md](docs/01-guides/21-cdn-edge-architecture.md)에서 게임/영상 서비스 CDN 아키텍처 확인
