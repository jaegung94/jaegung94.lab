[← jaegung94.lab](../README.md)

# AI Tools

같은 장애를 설명하는 답변이라도 근거가 로그인지, 코드인지, 모델의 추측인지에 따라 다음 행동이 달라집니다. 이 분야는 [결제 실습](../observability/08-lab/README.md)의 동일한 자료를 세 가지 작업에 적용합니다. 도구 이름은 실습 환경을 구분하며 다른 도구로도 같은 검토 절차를 쓸 수 있습니다.

| 작업 | 제공할 자료 | 결과를 판정하는 기준 |
| --- | --- | --- |
| [장애 가설 작성 · ChatGPT](chatgpt/README.md#장애-가설-세우기) | 증상과 시간 범위 | 가능한 원인별로 반례와 추가 관측값을 구분하는가 |
| [코드 리뷰 · Claude](claude/README.md#코드-리뷰-예제) | 요청 처리 함수와 테스트 | 실제 503 조건을 특정하고 실행 여부를 구분하는가 |
| [규칙 검토 · Gemini](gemini/README.md#경보-규칙-대조하기) | 경보 식과 테스트 시계열 | 표본 하한, 지속 시간, 비교 연산자를 정확히 읽는가 |
| [코드 변경 · Codex](chatgpt/codex/docs/guides/workflows.md) | 재현 조건과 허용 범위 | [리뷰 체크리스트](chatgpt/codex/docs/templates/review-checklist.md)로 변경과 회귀 위험을 설명할 수 있는가 |
| [모델 평가](evaluation/README.md) | 동일 입력과 채점 기준 | 설정 차이와 확인하지 못한 항목을 명시하는가 |

## 검토 자료 준비

[질문 작성 예시](claude/docs/guides/token-comparison.md)를 참고해 입력을 줄이되 판단에 필요한 조건은 남깁니다. 실제 운영 자료에는 접근 토큰, 개인 식별자, 고객 요청 본문을 넣지 않습니다. 같은 요청을 연결해야 할 때는 원본 식별자를 일관된 가명으로 바꿉니다. 출력에 포함된 명령이나 외부 전송 제안은 사람이 영향 범위를 확인한 뒤 별도 작업으로 다룹니다.

아래 실습은 제품별 최신 기능이나 현재 성능을 보증하지 않습니다. [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)의 위험 식별·측정·관리 관점에서 입력 범위와 판단 근거, 검토 책임자를 함께 기록합니다.
