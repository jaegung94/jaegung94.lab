[jaegung94.lab](../../README.md) / [AI Tools](../README.md)

# Claude

[Claude](https://claude.ai/)에 코드 리뷰를 요청할 때는 **어느 파일의 어떤 동작을 확인할지** 먼저 정합니다. 이번에는 상태 확인 요청이 성공해도 결제 요청이 실패할 수 있는 이유를 찾습니다.

## Claude 모델과 도구

| 발표일 | 바뀐 점 |
| --- | --- |
| 2023-03-14 | Anthropic이 [Claude와 Claude Instant](https://www.anthropic.com/news/introducing-claude)를 함께 소개했습니다. |
| 2024-03-04 | [Claude 3](https://www.anthropic.com/news/claude-3-family)에서 Haiku, Sonnet, Opus 세 모델을 발표했습니다. 작업에 따라 속도와 비용, 복잡한 문제를 다루는 능력을 비교할 수 있게 됐습니다. |
| 2025-02-24 | [Claude 3.7 Sonnet과 Claude Code](https://www.anthropic.com/news/claude-3-7-sonnet)를 공개했습니다. Claude Code는 터미널에서 저장소를 다루는 도구입니다. |

## 코드 리뷰 예제

[결제 데모의 요청 처리 함수](../../observability/08-lab/demo/server.py#L126-L172)와 [테스트 코드](../../observability/08-lab/demo/test_demo.py#L32-L63)를 함께 제공합니다.

```text
이 데모에 GET /healthz, /checkout, /checkout?fail=1을 한 번씩 보냈어.
응답 코드, 결제 카운터에 포함되는지, 로그에 남는 오류를 표로 정리해 줘.
어떤 조건이 503을 만드는지 코드로 설명해 줘.
실제 외부 결제사에 요청했는지도 근거를 들어 판단해 줘. 코드는 변경하지 마.
```

<details>
<summary>코드와 대조할 답</summary>

| 경로 | 응답 | 결제 카운터 | 결제 오류 기록 |
| --- | ---: | --- | --- |
| `/healthz` | 200 | 제외 | 결제 로그 없음 |
| `/checkout` | 200 | `2xx` 한 건 | 없음 |
| `/checkout?fail=1` | 503 | `5xx` 한 건 | `payment_timeout` |

`parse_qs`가 읽은 `fail` 값이 `["1"]`이면 데모가 대기 시간을 늘리고 503을 반환합니다. 이 함수는 외부 결제사 호출을 모의합니다. 로그의 `payment_timeout`만 보고 실제 결제사에 장애가 있었다고 단정할 수 없습니다.

</details>

저장소 루트에서 다음 명령으로 [두 테스트](../../fundamentals/09-observability/practice.md#결제-장애)를 실행합니다. HTTP 503은 테스트의 기대값이므로 정상 실행 시 마지막 줄에 `OK`가 표시됩니다.

```sh
python3 -B -m unittest discover -s observability/08-lab/demo -v
```

## 요청 작성

1. [프롬프트 작성 기준](docs/rules/prompt-rules.md)에 맞춰 대상 파일과 변경할 범위를 적습니다.
2. [토큰 추정 방법](docs/guides/token-estimation.md)으로 입력량을 확인하고 중복된 설명을 덜어냅니다.
3. 답변의 근거가 될 코드와 검증 기준을 함께 명시합니다.

## 운영 문서 양식

[서비스 설명서](docs/templates/service-doc.md) · [작업 절차서](docs/templates/runbook.md) · [장애 보고서](docs/templates/incident-report.md)

[Claude 사용법](docs/guides/claude-guide.md) · [심화 활용](docs/guides/advanced-techniques.md) · [전체 문서](INDEX.md)

[작업 규칙](docs/rules/README.md) · [역할별 프롬프트](docs/agents/) · [작업 기록](ops/) · [AI 작업 지침](assistant-guide.md)

[다음 실습 · Gemini로 경보 규칙 대조하기 →](../gemini/README.md#경보-규칙-대조하기)

<details>
<summary>관련 파일과 참고 자료</summary>

- [Agent: Claude Doc Writer](docs/agents/doc-writer.md)
- [Agent: Prompt Coach](docs/agents/prompt-coach.md)
- [Agent: TokenOps Analyst](docs/agents/tokenops-analyst.md)
- [Agent: Workflow Designer](docs/agents/workflow-designer.md)

</details>
