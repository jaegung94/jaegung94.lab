# Kubernetes 문서 에이전트

이 디렉터리는 Kubernetes 문서 작성, YAML 검토, 장애 진단, Operator 설계 검토에 사용할 수 있는 AI 에이전트 프롬프트를 모아둡니다. 각 문서는 특정 역할을 가진 에이전트의 책임, 판단 기준, 출력 형식을 정의합니다.

## 빠른 선택 기준

| 목적 | 사용할 문서 | 설명 |
|------|-------------|------|
| 문서 초안 작성/개선 | [doc-writer.md](doc-writer.md) | Kubernetes 개념 문서, 운영 문서, 예제 설명을 일관된 형식으로 작성 |
| YAML 매니페스트 검토 | [yaml-reviewer.md](yaml-reviewer.md) | 리소스 설정, 보안, 운영 안정성 관점에서 YAML 리뷰 |
| 장애 원인 분석 | [troubleshooter.md](troubleshooter.md) | Pod, Service, Network, Node 장애를 증상 중심으로 진단 |
| Operator/Controller 설계 검토 | [operator-advisor.md](operator-advisor.md) | CRD, Reconcile 루프, finalizer, status 설계 검토 |

## 문서 순서

1. [doc-writer.md](doc-writer.md) - 문서 작성용 에이전트 역할과 작성 원칙
2. [yaml-reviewer.md](yaml-reviewer.md) - Kubernetes YAML 리뷰 관점과 체크리스트
3. [troubleshooter.md](troubleshooter.md) - 장애 유형별 진단 명령어와 판단 흐름
4. [operator-advisor.md](operator-advisor.md) - Operator 패턴과 controller-runtime 기반 설계 조언

## 운영 기준 결론

- 에이전트 프롬프트는 단순 질문용이 아니라 반복 가능한 검토 기준으로 관리합니다.
- YAML 리뷰는 보안, 리소스, 가용성, 네트워크 노출, 업그레이드 영향을 함께 확인합니다.
- 장애 진단은 `kubectl describe`, 이벤트, 로그, 엔드포인트, 노드 상태 순서로 증거를 모읍니다.
- Operator 설계는 desired state, observed state, idempotent reconcile, finalizer 정리를 우선 검토합니다.
