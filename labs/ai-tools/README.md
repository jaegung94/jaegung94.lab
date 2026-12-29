[jaegung94.lab](../../README.md)

# AI Tools

코드 변경을 요청할 때 필요한 정보와 결과를 검증하는 방법을 정리합니다.

| 도구 | 가이드 | 작업 자료 |
| --- | --- | --- |
| [Claude](claude-basic/README.md) | [프롬프트 구성](claude-basic/docs/rules/prompt-rules.md) | [질문 범위에 따른 토큰 사용량 비교](claude-basic/docs/guides/token-comparison.md) |
| [Codex CLI](codex-basic/README.md) | [코드 수정과 테스트](codex-basic/docs/guides/workflows.md) | [변경 요청서](codex-basic/docs/templates/change-request.md) · [리뷰 체크리스트](codex-basic/docs/templates/review-checklist.md) |

## 코드 리뷰 예제

시세 API에서 데이터베이스 장애가 발생했을 때의 동작을 검토합니다. [상태 검사 코드](../projects/claude-driven-platform/apps/crypto-price-api/internal/handler/handler.go)와 [배포 설정](../projects/claude-driven-platform/apps/crypto-price-api/helm/templates/deployment.yaml) 두 파일만 사용합니다.

**리뷰 요청**

> DB 연결이 끊겼을 때 `/health`와 `/ready`가 각각 반환하는 HTTP 상태 코드를 확인해 주세요. 각 경로를 호출하는 Kubernetes 검사와 근거가 되는 함수 이름을 표로 정리해 주세요. 코드는 변경하지 마세요.

**검증 기준**

- `Health`는 DB에 접근하지 않고 200을 반환합니다. 배포 설정의 `livenessProbe`가 이 경로를 호출합니다.
- `Ready`는 DB 연결 확인에 실패하면 503을 반환합니다. `readinessProbe`가 이 경로를 호출합니다.
- 파일에서 확인한 동작과 실제 클러스터에서 테스트한 결과를 구분합니다.

[시세 알림 서비스 개발에 Claude를 사용한 과정](../projects/claude-driven-platform/docs/ai-workflow.md) · [설계 결정 기록](../projects/claude-driven-platform/docs/decisions/INDEX.md)
