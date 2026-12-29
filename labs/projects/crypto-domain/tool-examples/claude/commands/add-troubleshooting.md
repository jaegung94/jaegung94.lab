# /add-troubleshooting — 트러블슈팅 섹션 추가

## 사용법

```
/add-troubleshooting <파일 경로> <증상 설명>
```

**예시:**
```
/add-troubleshooting docs/node-operations/ethereum-node-guide.md "노드 동기화가 멈추고 피어가 0이 됨"
/add-troubleshooting docs/exchange-ops/deposit-detection.md "ERC-20 입금이 ETH 전송과 달리 감지 안 됨"
```

## 실행 내용

지정한 파일의 `## 4. 트러블슈팅` 섹션에 새 항목을 추가합니다.

### 작성 형식 (rules/doc-writing.md 준수)

```markdown
### <증상 제목>

**증상**
- 정확한 오류 메시지 또는 관찰되는 현상

**원인**
- 근본 원인 설명 (추측 금지, 실제 메커니즘 기반)

**진단 명령어**
\```bash
# 상태 확인
<진단 명령어>
\```

**해결 방법**
\```bash
# 해결 명령어
<해결 명령어>
\```

**예방**
- 재발 방지를 위한 설정 또는 모니터링 방법
```

### 규칙

1. 추측성 원인 설명 금지 — 실제 메커니즘 기반으로 작성
2. 진단 명령어 필수 포함
3. 해결 명령어는 복붙 즉시 실행 가능한 수준
4. 기존 트러블슈팅 항목과 중복 금지 (먼저 확인 후 추가)
