# 컨테이너와 Kubernetes

[전체 목차](../../README.md) · [원본 커밋](../../SOURCES.md)

| 학습 순서 | 실습에서 다루는 내용 | 자료 |
| --- | --- | --- |
| 1. [docker-practice](docker-practice/README.md) | 이미지 빌드, 네트워크, 볼륨과 Compose | [문서](docker-practice/docs/README.md) · [실습 파일](docker-practice/ops/README.md) · [원본 가이드](docker-practice/assistant-guide.md) |
| 2. [k8s-basic](k8s-basic/README.md) | 쿠버네티스 오브젝트, 보안, 컨트롤러와 운영 진단 | [문서](k8s-basic/docs/README.md) · [실습 파일](k8s-basic/ops/README.md) · [원본 가이드](k8s-basic/assistant-guide.md) |
| 3. [helm-practice](helm-practice/README.md) | 차트 템플릿, 환경별 값과 배포 관리 | [문서](helm-practice/docs/README.md) · [실습 파일](helm-practice/ops/README.md) · [원본 가이드](helm-practice/assistant-guide.md) |
| 4. [harbor-practice](harbor-practice/README.md) | 컨테이너 이미지 레지스트리, 복제 및 접근 관리 | [문서](harbor-practice/docs/README.md) · [실습 파일](harbor-practice/ops/README.md) · [원본 가이드](harbor-practice/assistant-guide.md) |
| 5. [karpenter-practice](karpenter-practice/README.md) | EKS 노드 프로비저닝과 비용 최적화 | [문서](karpenter-practice/docs/README.md) · [실습 파일](karpenter-practice/ops/README.md) · [원본 가이드](karpenter-practice/assistant-guide.md) |
| 6. [keda-practice](keda-practice/README.md) | 큐와 메트릭 기반 워크로드 자동 확장 | [문서](keda-practice/docs/README.md) · [실습 파일](keda-practice/ops/README.md) · [원본 가이드](keda-practice/assistant-guide.md) |
| 7. [kyverno-practice](kyverno-practice/README.md) | 리소스 정책, 검증과 이미지 서명 확인 | [문서](kyverno-practice/docs/README.md) · [실습 파일](kyverno-practice/ops/README.md) · [원본 가이드](kyverno-practice/assistant-guide.md) |

## 차트 실습 범위

먼저 [my-app](helm-practice/ops/charts/my-app/)과 [production-app](helm-practice/ops/charts/production-app/)으로 시작하세요. 원본 Helmfile의 frontend 차트와 worker 일부 환경 파일·템플릿은 예제에 없습니다. 인프라 차트에도 별도 의존성이 있습니다. 전체 환경을 바로 동기화하지 마세요.
