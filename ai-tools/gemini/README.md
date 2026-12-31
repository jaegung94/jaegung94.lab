[jaegung94.lab](../../README.md) / [AI Tools](../README.md)

# Gemini

[Gemini](https://gemini.google.com/)는 Google의 모델군과 대화 앱에 함께 쓰이는 이름입니다. 여러 파일을 함께 읽을 때는 답변의 각 값이 **어느 파일의 어떤 설정에서 나온 것인지** 물어봅니다.

## Gemini 모델과 앱

| 발표일 | 바뀐 점 |
| --- | --- |
| 2023-12-06 | [Gemini 1.0](https://blog.google/innovation-and-ai/technology/ai/google-gemini-ai/)을 Ultra, Pro, Nano 세 가지로 발표했습니다. 텍스트, 코드, 이미지 등 여러 형태의 입력을 함께 다루도록 설계했습니다. |
| 2024-02-08 | [Bard의 이름이 Gemini로 바뀌고](https://blog.google/products-and-platforms/products/gemini/bard-gemini-advanced-app/) Gemini Advanced가 등장했습니다. |
| 2024-05-30 | [Gemini 1.5 Pro와 Flash](https://developers.googleblog.com/en/gemini-15-pro-and-15-flash-now-available/)의 정식 버전을 발표했습니다. |
| 2026-11-18 | Google이 소프트웨어 개발과 과학 등의 복잡한 작업을 위한 [Gemini 4 Neon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/)을 소개했습니다. |

## 경보 규칙 대조하기

[Prometheus 경보 규칙](../../observability/monitoring-test-1/monitoring/prometheus/rules.yml#L1-L25)과 [규칙 테스트](../../observability/monitoring-test-1/monitoring/prometheus/rules.test.yml#L18-L70)를 파일명과 함께 제공합니다. 데모를 실행했다면 같은 시간대의 Grafana 오류율 그래프도 첨부해 봅니다.

```text
CheckoutErrorBudgetBurn 규칙과 테스트를 비교해 줘.
10초만 오류가 급증한 경우, 두 인스턴스에서 합산 10% 오류가 지속된 경우,
매분 6건이 전부 실패한 경우를 각각 표로 정리해 줘.
1분·5분 오류율, 최소 요청 수, 지속 시간 중 어느 조건이 결정적이었는지 적고
테스트에서 실제로 확인하는 시점과 상태를 근거로 들어 줘.
```

<details>
<summary>테스트의 기대값과 비교하기</summary>

| 상황 | 테스트가 확인하는 결과 | 판단 근거 |
| --- | --- | --- |
| 10초간 오류 급증 | 5분 20초에 `pending`, 11분 시점에서 직전 6분간 `firing` 기록 없음 | 조건이 2분간 유지되지 않음 |
| 두 인스턴스 합산 10% 오류 | 1분 30초에는 경보 없음, 3분에 서비스 경보 1개, 6분 10초에는 해제 | 두 구간의 오류율과 요청 수 조건이 2분간 유지된 뒤 회복 |
| 분당 6건 전부 실패 | 6분 동안 `firing` 기록 없음 | 1분 추정 요청 수가 30건 미만 |

오류율 기준은 두 구간 모두 **1.44% 초과**입니다. 경보가 발생한 시각과 수신기에 실제 메시지가 도착한 시각은 다를 수 있습니다. [알림 경로 실습](../../observability/monitoring-test-1/README.md#첫-장애를-재현하기)에서 두 시각을 대조합니다.

</details>

[다음 실습 · 같은 질문으로 공개 모델 비교하기 →](../open-source/README.md)
