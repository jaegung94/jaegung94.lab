[← jaegung94.lab](../README.md)

# <img src="../.github/images/ai-tools.svg" width="44" alt="">AI Tools

**결제 요청이 모두 실패했는데 왜 알림이 오지 않았을까?** [결제 API 실습](../observability/monitoring-test-1/README.md)의 응답, 서버 코드, 경보 규칙을 차례로 확인합니다. 각 실습에는 그대로 쓸 수 있는 질문과 답을 검증할 원본 파일이 있습니다.

## 프론티어 모델

| 서비스·모델군 | 첫 공개 | 대표 모델 | 결제 API 실습 |
| --- | --- | --- | --- |
| **[ChatGPT](chatgpt/README.md)** | [2022-11-30](https://openai.com/index/chatgpt/) | GPT-6.3 Astra | [장애 가설 세우기](chatgpt/README.md#장애-가설-세우기) |
| **[Claude](claude/README.md)** | [2023-03-14](https://www.anthropic.com/news/introducing-claude) | Opus 5.6 · Sonnet 5.6 | [Python 코드에서 503의 조건 찾기](claude/README.md#코드-리뷰-예제) |
| **[Gemini](gemini/README.md)** | [2023-12-06](https://blog.google/innovation-and-ai/technology/ai/google-gemini-ai/) | Gemini 4 Neon | [경보 규칙과 테스트 대조하기](gemini/README.md#경보-규칙-대조하기) |

첫 공개일은 각 회사가 해당 서비스나 모델군을 처음 발표한 날입니다. 대표 모델은 2026-12-31에 확인한 예시입니다.

## 오픈소스 모델 Top 5

**2026-12-31 KST 기준** · [Artificial Analysis Intelligence Index v5.1.1](https://artificialanalysis.ai/leaderboards/models/)에서 가중치 라이선스가 MIT 또는 Apache-2.0인 모델을 점수순으로 추렸습니다.

| 순위 | 모델 및 평가 설정 | 개발사 | 점수 | 가중치 라이선스 |
| ---: | --- | --- | ---: | --- |
| 1 | [Ling 3.3 Flash](https://huggingface.co/inclusionAI/Ling-3.3-flash) | InclusionAI | 41 | MIT |
| 2 | [DeepSeek V4.1 Flash 1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) (Max) | DeepSeek | 40 | MIT |
| 3 | [Xing4.1-Flash](https://huggingface.co/XingChen-AGI/Xing4.1-Flash/tree/main) | China Telecom AI | 33 | Apache-2.0 |
| 4 | [Muse Glimmer 1.5](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) (Xhigh) | Meta | 31 | Apache-2.0 |
| 5 | [Inkling 2 Small](https://huggingface.co/thinkingmachines/Inkling-2-Small) | Thinking Machines | 28 | Apache-2.0 |

[같은 경보 규칙으로 모델 답변 비교하기](open-source/README.md) · [평가 방법](https://artificialanalysis.ai/methodology/intelligence-benchmarking)

<details>
<summary>순위 선정 기준과 한계</summary>

- [공개 가중치 모델](https://artificialanalysis.ai/models/open-source) 중 순위표의 `Current` 항목과 각 개발사의 모델 카드를 대조했습니다. 별도 이용 조건이 붙은 모델은 제외했습니다. 같은 모델에 추론 설정이 여러 개면 최고점 한 건만 남겼습니다.
- 지식 업무, 코딩, 과학, 일반 능력의 비중은 각각 25%입니다. 영어 중심의 종합 지수라 한국어 설명 품질이나 사내 서버에서의 응답 속도는 별도로 확인해야 합니다.
- 이 표는 가중치의 라이선스만 확인했습니다. [OSI의 오픈소스 AI 정의](https://opensource.org/ai/open-source-ai-definition)는 학습 데이터에 관한 정보와 학습 코드까지 다룹니다.
- 위 표는 확인일에 기록한 값입니다. 원본 순위표가 바뀌면 지수 버전과 평가 설정도 함께 확인하세요.

</details>

## 도구별 가이드

[Claude 질문 다듬기](claude/docs/guides/token-comparison.md) · [Codex로 버그 수정하기](chatgpt/codex/docs/guides/workflows.md) · [코드 리뷰 체크리스트](chatgpt/codex/docs/templates/review-checklist.md)
