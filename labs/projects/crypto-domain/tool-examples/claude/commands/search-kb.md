# /search-kb — 지식 베이스 검색

## 사용법

```
/search-kb <키워드>
```

**예시:**
```
/search-kb ERC-20 입금 감지
/search-kb Reorg
/search-kb KMS 서명
/search-kb Geth 동기화
```

## 실행 내용

`docs/` 디렉토리 전체를 대상으로 키워드를 검색하고, 관련 내용을 요약하여 반환합니다.

### 검색 절차

1. 입력 키워드로 `docs/` 내 모든 `.md` 파일 전문 검색
2. 관련도 높은 섹션 상위 5개 추출
3. 각 결과에 대해 파일 경로 + 관련 내용 요약 출력

### 출력 형식

```
## 검색 결과: "<키워드>"

### 1. docs/<카테고리>/<파일>.md
**관련 섹션**: ## <섹션명>
**요약**: <해당 내용 2~3문장 요약>

### 2. ...

---
더 자세한 내용은 해당 파일을 열어서 확인하세요.
관련 에이전트: `agents/<에이전트>.md`
```

### 검색 팁

- 한국어 + 영어 동시 검색 가능: `/search-kb 입금 detection`
- 특정 카테고리 한정: `/search-kb [security] KMS`
- 코드 예제 검색: `/search-kb [code] eth_getTransactionReceipt`
