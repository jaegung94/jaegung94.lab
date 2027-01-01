[← Observability](../README.md)

# 오류 한 건을 다시 찾을 수 있는 로그

결제 오류율이 올랐다는 알림을 받았습니다. 당장 궁금한 건 같은 오류가 반복되는지, 어느 요청부터 살펴볼지입니다. 이때 서버마다 시간대와 오류 표현이 다르면 로그를 모아 두고도 한 줄씩 읽게 됩니다. 운영에 필요한 필드는 당직자가 먼저 던질 질문에서 정합니다.

## 서비스에서 요청 한 건으로 좁히기

[실습 앱](../08-lab/demo/server.py)이 남기는 JSON에서 일부 값만 뽑은 예시입니다.

```json
{"service":"checkout","route":"/checkout","status":503,"level":"error","duration_ms":121,"error":"payment_timeout","trace_id":"0123456789abcdef0123456789abcdef"}
```

먼저 Grafana Explore의 시간 범위를 장애 전후 10분으로 맞추고 Loki에서 다음 식을 실행합니다.

```logql
{service_name="checkout"} |= "payment_timeout" | json | __error__="" | status=503
```

결과에서 실제 `trace_id`를 복사해 아래 문자열을 교체합니다. 첫 검색은 같은 유형의 실패를 찾고 두 번째 검색은 그중 요청 한 건이 남긴 다른 기록을 찾습니다.

```logql
{service_name="checkout"} |= "0123456789abcdef0123456789abcdef"
```

[Alloy 설정](../08-lab/monitoring/alloy/config.alloy)은 서비스 이름을 스트림 라벨로 두고 앱의 타임스탬프를 읽습니다. 요청마다 달라지는 ID까지 라벨로 만들면 [Loki 스트림 수](https://grafana.com/docs/loki/latest/get-started/labels/cardinality/)가 급증합니다. 검색에 필요한 ID는 JSON에 남기고 세션 토큰, 카드 번호, 요청 본문은 애초에 기록하지 않습니다.

## 오류가 있었는데 검색이 비었다면

1. **필터를 줄입니다.** `{service_name="checkout"}`만 남기고 같은 시간에 정상 로그가 보이는지 확인합니다. 정상 로그도 없다면 오류 종류를 더 추측할 단계가 아닙니다.
2. **원본을 확인합니다.** 앱이 쓰는 `/var/log/demo/checkout.jsonl`과 Alloy가 읽는 파일이 같은 볼륨에 있는지 확인합니다. 교체된 파일의 마지막 시각과 새 파일의 첫 시각을 비교합니다.
3. **기록 시각과 도착 시각을 나눕니다.** 10분 늦게 전송된 로그가 원래 발생 시각에 나타날 수 있습니다. 고유한 테스트 ID를 보내고 언제 검색되기 시작하는지 측정합니다.
4. **저장과 조회의 범위를 맞춥니다.** 운영 게이트웨이는 쓰기 테넌트를 `platform`으로 고정합니다. 같은 테넌트를 읽는 승인된 데이터 소스인지 확인합니다.

복구 후에는 장애 구간에 보낸 테스트 ID 중 빠진 것과 중복된 것을 셉니다. 새 로그가 다시 보이더라도 이전 구간에 빈틈이 남을 수 있습니다.

[Loki 운영 자료](loki/README.md) · [LogQL 연습](loki/docs/04-logql/logql-basics-guide.md) · [다음 글 · 승인 호출 추적](../05-traces/README.md)
