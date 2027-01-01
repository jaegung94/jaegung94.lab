[← DevOps & Platform](../README.md) · [Lab](../../README.md)

# 관측 데이터와 장애 진단

장애가 진행 중인데 그래프의 오류 건수가 갑자기 0으로 떨어진다. 요청이 모두 성공했을 수도 있다. 대시보드가 [시계열 누락](https://prometheus.io/docs/prometheus/latest/querying/basics/)을 0으로 표시한다면 오류를 기록하던 프로세스가 멈춰도 같은 모습이 보인다. 그래서 대시보드를 만들 때는 사용자 요청이 흐르는 길과 그 요청의 기록이 대시보드에 도착하는 길을 따로 그려 본다. 어느 한쪽이 끊겨도 다른 쪽에서 남길 증거가 필요하다.

아래는 Prometheus 3.x의 전통적 히스토그램과 전송 대기열을 지원하는 OpenTelemetry Collector exporter를 가정한다. 네이티브 히스토그램은 쿼리와 집계 방식이 다르다.

## 지연의 기준을 먼저 정한다

[네 가지 핵심 신호](https://sre.google/sre-book/monitoring-distributed-systems/)인 트래픽, 지연, 오류, 포화도를 기준으로 시작한다. 게이트웨이에서 받은 요청 수와 애플리케이션에서 완료한 요청 수를 비교하면 서버에 도착하기 전의 실패를 찾는 데 도움이 된다. 두 값의 차이에는 재시도와 아직 처리 중인 요청도 섞이므로 그대로 실패 건수로 세지 않는다.

다음은 `http_request_duration_seconds`에 처리 시간을 초 단위로 기록한다고 가정한 예다. 서비스별로 최근 5분간 완료한 요청의 95번째 백분위 지연을 추정한다.

```promql
histogram_quantile(
  0.95,
  sum by (service, le) (
    rate(http_request_duration_seconds_bucket[5m])
  )
)
```

[`rate`](https://prometheus.io/docs/prometheus/latest/querying/functions/)를 먼저 적용해야 개별 프로세스의 카운터 초기화를 감지할 수 있다. 이어서 같은 경계값 `le`끼리 묶어 집계한다. 인스턴스마다 요청 수가 다르므로 이미 계산한 백분위들의 평균으로 전체 분포를 복원할 수 없다. [버킷 경계](https://prometheus.io/docs/practices/histograms/)는 인스턴스 사이에 맞추고 중요한 지연 기준 근처에 촘촘히 둔다. 버킷과 레이블 조합을 늘릴수록 저장할 시계열도 늘어난다.

## 그래프의 빈칸을 추적한다

요청 ID는 매 요청마다 달라지므로 메트릭 레이블에서는 제외한다. 대신 [W3C Trace Context](https://www.w3.org/TR/trace-context/)로 전파된 trace ID를 로그에 남기면 느렸던 요청 하나가 어느 구간에서 기다렸는지 따라갈 수 있다. 샘플링으로 해당 트레이스가 남지 않을 가능성도 고려한다.

수집 지연이 의심되면 외부 요청 기록, 마지막 수집 시각, [Collector 전송 대기열](https://opentelemetry.io/docs/collector/resiliency/)의 점유량과 전송 실패를 대조한다. 예를 들어 남은 공간이 600배치이고 초당 30배치를 받으면서 20배치를 보낸다면 같은 조건에서 약 60초 뒤 꽉 찬다. 이 계산은 대기열 단위가 배치이고 유입과 전송 속도가 일정할 때만 맞는다.

저장소가 복구돼도 전송 속도가 유입 속도를 넘어야 밀린 데이터가 줄어든다. 최신 기록의 시각이 현재에 가까워졌는지 확인하고 유실된 구간은 표시해 둔다. 빈칸을 0으로 채우면 장애 시간의 성공률까지 달라진다.

[다음 · SRE와 오류 예산](../11-sre/README.md)
