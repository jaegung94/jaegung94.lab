[← jaegung94.lab](../../README.md)

# <img src="../../.github/images/ai-tools.svg" width="44" alt="">AI Tools

**[Claude에 보낼 질문 다듬기](claude-basic/docs/guides/token-comparison.md)**<br>
코드 설명을 요청하는 두 가지 질문의 예상 토큰 수를 비교합니다.

**[Codex에 버그 수정을 맡기는 순서](codex-basic/docs/guides/workflows.md)**<br>
문제가 있는 파일을 찾고 수정한 뒤, 해당 동작만 골라 테스트합니다.

**[코드 리뷰에서 놓치기 쉬운 다섯 가지](codex-basic/docs/templates/review-checklist.md)**<br>
요구사항, 불필요한 변경, 예외 처리, 테스트, 문서를 점검합니다.

<details>
<summary>코드 리뷰 예제와 도구별 가이드</summary>

### 코드 리뷰 예제

[시세 API 코드](../projects/claude-driven-platform/apps/crypto-price-api/internal/handler/handler.go)와 [Kubernetes 배포 설정](../projects/claude-driven-platform/apps/crypto-price-api/helm/templates/deployment.yaml)을 함께 열고 다음과 같이 요청합니다.

> DB 연결이 끊기면 `/health`와 `/ready`가 각각 어떤 HTTP 상태 코드를 반환하나요? 각 경로를 호출하는 Kubernetes 검사와 근거가 되는 함수 이름을 표로 정리해 주세요. 코드는 변경하지 마세요.

| 경로 | 함수 | Kubernetes 검사 | DB 연결 실패 시 |
| --- | --- | --- | --- |
| `/health` | `Health` | `livenessProbe` | 200 |
| `/ready` | `Ready` | `readinessProbe` | 503 |

- **Claude** · [시작하기](claude-basic/README.md) · [프롬프트 구성](claude-basic/docs/rules/prompt-rules.md) · [시세 서비스 개발 기록](../projects/claude-driven-platform/docs/ai-workflow.md)
- **Codex** · [시작하기](codex-basic/README.md) · [변경 요청서](codex-basic/docs/templates/change-request.md)

</details>
