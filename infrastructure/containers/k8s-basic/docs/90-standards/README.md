# 문서 작성과 운영 규칙

이 디렉터리는 Kubernetes 문서를 일관되게 작성하고, YAML과 운영 절차를 검토할 때 적용할 공통 기준을 정리합니다. 새 문서를 추가하거나 운영 체크리스트를 만들 때 먼저 참고하는 규칙 모음입니다.

## 빠른 선택 기준

| 목적 | 읽을 문서 | 설명 |
|------|-----------|------|
| 문서 형식 맞추기 | [doc-writing.md](doc-writing.md) | 개요, 핵심 설명, YAML 예시, 트러블슈팅 형식 |
| YAML 작성 기준 확인 | [k8s-conventions.md](k8s-conventions.md) | labels, namespace, resources, probes, securityContext 관례 |
| 상태 확인 기준 | [monitoring.md](monitoring.md) | kubectl 명령어, 로그, 이벤트, 메트릭 확인 |
| 보안 검토 | [security-checklist.md](security-checklist.md) | Pod 보안, RBAC, Secret, NetworkPolicy, 이미지 보안 |

## 문서 순서

1. [doc-writing.md](doc-writing.md) - Kubernetes 문서 작성 구조와 표현 규칙
2. [k8s-conventions.md](k8s-conventions.md) - Kubernetes 리소스 작성 관례
3. [monitoring.md](monitoring.md) - 운영 상태 확인과 알람 기준
4. [security-checklist.md](security-checklist.md) - 보안 리뷰 체크리스트

## 운영 기준 결론

- 새 문서는 [doc-writing.md](doc-writing.md)의 목차 구조를 우선 따릅니다.
- YAML 예시는 실무 적용 가능한 값과 함께 왜 필요한지 설명합니다.
- 보안 검토는 배포 직전이 아니라 설계 단계에서 수행합니다.
- 모니터링 기준은 장애 시 사용할 명령어와 정상/비정상 판단 기준을 같이 남깁니다.
