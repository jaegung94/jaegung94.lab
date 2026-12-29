# /new-doc — 새 문서 스캐폴딩

## 사용법

```
/new-doc <카테고리> <주제>
```

**예시:**
```
/new-doc exchange-ops reorg-handling
/new-doc blockchain-basics layer2-overview
/new-doc monitoring on-call-playbook
```

## 실행 내용

아래 절차로 `docs/<카테고리>/<주제>.md` 파일을 생성합니다.

1. `templates/blockchain-doc.md` 템플릿을 로드
2. `rules/doc-writing.md` 규칙을 적용
3. `rules/blockchain-conventions.md` 코드 규칙을 적용
4. 카테고리에 따라 관련 에이전트 페르소나 적용:
   - `blockchain-basics` → `agents/blockchain-advisor.md`
   - `node-operations` → `agents/node-operator.md`
   - `tokens-and-defi` → `agents/token-analyst.md`
   - `exchange-ops` → `agents/exchange-ops.md`
   - `security` → `agents/security-reviewer.md`
5. 다음 5개 섹션을 포함한 완성된 문서 작성:
   - `## 1. 개요` — 무엇인지, 왜 중요한지 (3문장 이내)
   - `## 2. 개념 설명` — 원리, 동작 방식, Best Practice
   - `## 3. 실습 / 코드 예제` — 복붙 즉시 적용 가능한 코드
   - `## 4. 트러블슈팅` — 증상 → 원인 → 해결 (최소 3개)
   - `## 5. 모니터링 및 확인` — 상태 확인 명령어/방법
6. `README.md`의 관련 주제에 새 파일 추가
