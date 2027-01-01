[← Observability](../README.md)

# 메트릭으로 고객 영향을 계산하기

서버 A는 요청 10건 중 5건을 실패했고, 서버 B는 990건을 모두 성공했습니다. 두 서버의 오류율을 평균 내면 25%입니다. 고객이 보낸 1,000건 가운데 실패한 건 5건이니 전체 오류율은 0.5%입니다. 어떤 값을 당직자에게 보여 주느냐에 따라 같은 사건이 전혀 다른 규모로 보입니다.

## 한 가지 분모로 시작하기

아래는 [실습 규칙](../08-lab/monitoring/prometheus/rules.yml)에서 5분 오류율을 구하는 식입니다. 결과가 `0.005`라면 Grafana에서 0.5%로 표시합니다.

```promql
sum by (service) (rate(demo_http_requests_total{job="checkout",status_class="5xx"}[5m]))
/
sum by (service) (rate(demo_http_requests_total{job="checkout"}[5m]))
```

카운터는 프로세스를 재시작하면 작아질 수 있습니다. [PromQL의 rate 함수](https://prometheus.io/docs/prometheus/latest/querying/functions/#rate)를 개별 시계열에 적용해 초기화를 처리한 뒤 합산합니다. 앱은 `/checkout`만 세기 때문에 상태 점검을 자주 해도 분모가 늘지 않습니다. 운영에서 결제 거절을 HTTP 200으로 반환한다면 이 식이 놓치는 실패가 있습니다. 먼저 정상적인 카드 거절과 시스템 처리 실패를 구분할 결과 코드를 합의해야 합니다.

## 오류가 사라졌을 때 먼저 볼 두 값

```promql
sum by (service) (rate(demo_http_requests_total{job="checkout"}[1m]))
```

```promql
up{job="checkout"}
```

요청량이 0이면 오류율의 분모도 0입니다. `up`이 0인 타깃은 최근 수집에 실패했습니다. `up` 결과조차 없으면 발견된 타깃과 데이터 소스부터 확인합니다. 이 상태들을 모두 녹색 0%로 표시하면 장애를 가리게 됩니다.

지연 시간은 [실습 대시보드](../08-lab/monitoring/grafana/dashboards/checkout.json)처럼 같은 구간의 히스토그램 버킷을 합친 뒤 분위수를 추정합니다. 서버별 p95를 평균 내면 앞의 오류율과 비슷한 왜곡이 생깁니다.

```promql
histogram_quantile(0.95,
  sum by (le) (rate(demo_http_request_duration_seconds_bucket{job="checkout"}[5m]))
)
```

## 수집 주기를 바꾸기 전에

호스트 2,000대가 각 1,000개 시계열을 내보내면 15초 주기에 초당 약 13.3만 샘플입니다. 5초로 바꾸면 40만으로 늘고, 두 복제본의 중복 제거 전 전송량은 초당 80만 샘플입니다. 결제 경보만 빨리 받고 싶다면 우선 앱 수집 주기와 규칙 평가 주기를 검토하세요. 디스크 용량 지표까지 세 배로 읽어야 하는지 따로 판단할 수 있습니다.

| 선택지 | 도입을 검토할 상황 | 시험할 항목 |
| --- | --- | --- |
| [Prometheus](prometheus/README.md) | 단일 환경에서 지표와 경보를 다듬을 때 | 디스크가 찰 때까지 남은 기간과 재시작 시간 |
| [AMP 설계안](../01-architecture/capacity.md) | AWS에서 저장 계층 관리를 위임할 때 | 가장 큰 샤드의 전송량, 쿼터, 중복 제거 |
| [Mimir](mimir/README.md) | 여러 팀의 보관과 조회 한도를 분리할 때 | 특정 팀의 무거운 조회가 다른 팀에 미치는 영향 |
| [VictoriaMetrics](victoriametrics/README.md) | 직접 관리하는 클러스터의 저장 비용과 처리량을 비교할 때 | 노드 손실 시 부분 응답과 복제 비용 |

[PromQL 연습](prometheus/docs/04-query-rules/promql-guide.md) · [다음 글 · 오류 요청의 로그 찾기](../04-logs/README.md)
