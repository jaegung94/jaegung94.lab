[jaegung94.lab](../../README.md) / [AI Tools](../README.md)

# ChatGPT

[ChatGPT](https://chatgpt.com/)는 대화를 나누는 서비스입니다. GPT는 그 안에서 답변을 만드는 모델 계열입니다. 실습에서는 첫 질문에 증상만 주고, 후속 질문에서 코드를 보여 주며 판단이 어떻게 달라지는지 살펴봅니다.

## ChatGPT 출시와 주요 변화

| 발표일 | 바뀐 점 |
| --- | --- |
| 2022-11-30 | [ChatGPT 연구 프리뷰](https://openai.com/index/chatgpt/)가 공개됐습니다. GPT-3.5 계열 모델을 대화에 맞게 조정해 후속 질문을 이어 갈 수 있었습니다. |
| 2023-03-14 | [GPT-4](https://openai.com/index/gpt-4/)가 텍스트와 이미지를 입력받아 텍스트로 답하는 모델로 소개됐습니다. |
| 2024-05-13 | [GPT-4o](https://openai.com/index/hello-gpt-4o/)가 음성, 이미지, 텍스트를 한 모델에서 다루는 방식을 선보였습니다. |
| 2025-05-16 | [클라우드 코딩 에이전트 Codex](https://openai.com/index/introducing-codex/)가 저장소에서 코드를 수정하고 테스트하는 작업을 지원하기 시작했습니다. |

2026년 12월에 확인한 [GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/)의 활용 예시에는 기존 프로젝트의 코딩 규칙을 따르며 변경 사항을 검증하는 작업이 있습니다.

## 장애 가설 세우기

처음에는 아래 관찰값만 [ChatGPT](https://chatgpt.com/)에 줍니다. 결제 데모를 바탕으로 만든 가상 상황입니다.

```text
최근 5분 동안 매분 결제 요청이 6건씩 들어왔고 모두 503을 받았다.
같은 시간에 GET /healthz는 계속 200이었다. 당직 알림은 오지 않았다.

확인된 사실과 아직 검증하지 못한 원인을 분리해 줘.
원인 후보 두 가지와 각각을 확인할 자료를 하나씩 골라 줘.
```

첫 답변에서 결제사 장애나 알림 전송 실패를 단정하는지 살펴봅니다. 다음에는 [경보 규칙](../../observability/monitoring-test-1/monitoring/prometheus/rules.yml#L14-L25) 중 `CheckoutErrorBudgetBurn`을 같은 대화에 붙여 넣습니다.

```text
이 규칙에서 결제 오류율과 요청 수 조건을 따로 평가해 줘.
최근 1분의 추정 요청 수도 6건이라면 어느 조건 때문에 경보가 울리지 않을까?
지금도 원인을 단정할 수 없는 현상이 무엇인지 짚어 줘.
```

<details>
<summary>답변 확인하기</summary>

오류율은 100%지만 최근 1분의 추정 요청 수가 하한인 30건보다 적습니다. 이 조건만으로도 해당 경보가 울리지 않은 이유를 설명할 수 있습니다. 503을 반환한 원인은 여전히 서버 코드나 로그에서 확인해야 합니다.

</details>

## 코드 변경으로 이어질 때

[Codex CLI](codex/README.md)의 [변경 요청서](codex/docs/templates/change-request.md)에 재현 조건과 기대 결과를 남깁니다. 예를 들어 “요청 수가 분당 6건이고 모두 실패할 때 경보가 울리지 않는 기존 테스트를 찾아 설명하고, 분당 30건일 때 확인할 항목을 제안해 줘”라고 요청할 수 있습니다.

[다음 실습 · Claude로 503의 조건 찾기 →](../claude/README.md#코드-리뷰-예제)
