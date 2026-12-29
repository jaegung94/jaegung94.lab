[jaegung94.lab](../../../README.md) / [기초와 개발 도구](../README.md)

# DevOps · CI/CD

> **첫 질문**　[Jenkins가 만든 이미지를 Argo CD가 어떻게 배포할까?](docs/01-cicd/jenkins-argocd-cicd.md)

CI/CD, GitOps, 배포 전략, IaC, DevSecOps 운영 경험을 정리한 개인 지식 베이스입니다. Jenkins와 ArgoCD를 함께 사용하는 GitOps 기반 CI/CD 구축 흐름도 포함합니다.

## 시작하기

- [문서 목차](docs/README.md)
- [실습 자료](ops/README.md)
- [원본 AI 작업 지침](assistant-guide.md)

## 구조

| 경로 | 내용 |
|------|------|
| [docs/](docs/README.md) | CI/CD, GitOps, 배포, IaC, 보안 문서와 에이전트/규칙/템플릿 |
| [ops/](ops/README.md) | 향후 파이프라인 예제, Helm/Terraform/GitOps 실습 자산 |
| [assistant-guide.md](assistant-guide.md) | 원본 AI 작업 지침 |

## 학습 흐름

1. [docs/01-cicd/](docs/01-cicd/README.md)에서 Jenkins, GitHub Actions, ECR, 멀티 계정 파이프라인 이해
2. [docs/02-gitops/](docs/02-gitops/README.md)에서 ArgoCD와 GitOps 운영 방식 학습
3. [docs/03-deployment/](docs/03-deployment/README.md)에서 배포 전략과 Helm 릴리스 관리 학습
4. [docs/04-iac/](docs/04-iac/README.md), [docs/05-security/](docs/05-security/README.md)에서 Terraform 자동화와 DevSecOps 확장
