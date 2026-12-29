[jaegung94.lab](../../README.md) / [주제별 서가](../../README.md#주제별-서가)

# 모니터링과 관측성

결제 실패 알림을 받았다면 오류 비율을 먼저 보고, 실패한 요청의 로그에서 추적 ID를 찾아보세요. 한 요청이 어떤 서비스를 거쳤는지 트레이스로 확인할 수 있습니다.

| 실습 안내서 | 궁금한 내용부터 읽기 |
| --- | --- |
| **[결제 장애 실험](monitoring-test-1/README.md)** | [어떤 조건에서 당직자에게 알림이 갈까?](monitoring-test-1/README.md#알림이-울리는-기준) |
| **[Prometheus](prometheus-practice/README.md)** | [카운터로 초당 요청 수를 계산하려면?](prometheus-practice/docs/04-query-rules/promql-guide.md) |
| **[Grafana](grafana-practice/README.md)** | [대시보드 밖에서 쿼리를 바로 시험하려면?](grafana-practice/docs/02-datasources-explore/explore-guide.md) |
| **[Grafana Alloy](alloy-practice/README.md)** | [새로 뜬 Pod를 수집기가 어떻게 찾을까?](alloy-practice/docs/02-architecture-config/kubernetes-discovery-guide.md) |
| **[OpenTelemetry](opentelemetry-practice/README.md)** | [한 요청에서 생긴 여러 작업을 어떻게 연결할까?](opentelemetry-practice/docs/03-signals/tracing-guide.md) |
| **[Grafana Loki](loki-practice/README.md)** | [로그에서 오류가 난 줄만 찾으려면?](loki-practice/docs/04-logql/logql-basics-guide.md) |
| **[Grafana Mimir](mimir-practice/README.md)** | [Prometheus 메트릭을 장기 저장소로 보내려면?](mimir-practice/docs/03-ingestion/remote-write-guide.md) |
| **[VictoriaMetrics](victoriametrics-practice/README.md)** | [vmagent는 메트릭을 어디로 전달할까?](victoriametrics-practice/docs/03-ingestion-storage/vmagent-guide.md) |

## 이어서 해 볼 실험

[결제 한 건의 실패](../README.md#결제-장애)를 추적한 뒤 [서버 2,000대의 모니터링 설계](monitoring-test-1/docs/fleet-architecture.md)에서 서버 수와 수집 간격에 따라 저장량이 어떻게 달라지는지 계산해 보세요.

[블록체인 노드 알림 실습](../projects/crypto-domain/docs/monitoring/prometheus-setup.md)에서는 수집 대상이 응답하지 않을 때와 블록 동기화가 늦을 때를 구분합니다.

<details>
<summary>문서 목차와 실습 파일 모아 보기</summary>

**결제 장애 실험** · [문서](monitoring-test-1/docs/) · [검사](monitoring-test-1/checks/) · [데모](monitoring-test-1/demo/)<br>
결제 실패를 메트릭, 로그, 트레이스로 추적하는 통합 실험

**Prometheus** · [문서](prometheus-practice/docs/README.md) · [실습 파일](prometheus-practice/ops/README.md) · [원본 가이드](prometheus-practice/assistant-guide.md)<br>
스크레이핑, PromQL, 규칙과 알림

**Grafana** · [문서](grafana-practice/docs/README.md) · [실습 파일](grafana-practice/ops/README.md) · [원본 가이드](grafana-practice/assistant-guide.md)<br>
대시보드, 데이터 소스, SLO와 온콜

**Grafana Alloy** · [문서](alloy-practice/docs/README.md) · [실습 파일](alloy-practice/ops/README.md) · [원본 가이드](alloy-practice/assistant-guide.md)<br>
River 구성, Kubernetes 디스커버리와 수집 파이프라인

**OpenTelemetry** · [문서](opentelemetry-practice/docs/README.md) · [실습 파일](opentelemetry-practice/ops/README.md) · [원본 가이드](opentelemetry-practice/assistant-guide.md)<br>
Collector와 계측, 신호의 처리 및 전송

**Grafana Loki** · [문서](loki-practice/docs/README.md) · [실습 파일](loki-practice/ops/README.md) · [원본 가이드](loki-practice/assistant-guide.md)<br>
로그 수집, 레이블 설계와 LogQL

**Grafana Mimir** · [문서](mimir-practice/docs/README.md) · [실습 파일](mimir-practice/ops/README.md) · [원본 가이드](mimir-practice/assistant-guide.md)<br>
멀티 테넌트 메트릭 장기 저장과 규칙 관리

**VictoriaMetrics** · [문서](victoriametrics-practice/docs/README.md) · [실습 파일](victoriametrics-practice/ops/README.md) · [원본 가이드](victoriametrics-practice/assistant-guide.md)<br>
시계열 데이터 수집, 분산 저장과 쿼리

</details>

## 서버 수가 맞지 않을 때

모니터링 대상이 예상보다 적다면 [Ansible 자산 수집 사례](../cloud/ansible-test-1/scenarios/collection.md)에서 누락된 서버를 찾는 방법을 먼저 살펴보세요. 이후 [EC2 자동 발견과 수집 설정](monitoring-test-1/deploy/fleet/README.md)에서 모니터링 대상의 선택 조건을 확인합니다.

## 알림에서 요청까지

[알림 규칙 테스트](monitoring-test-1/monitoring/prometheus/rules.test.yml)에서 어떤 조건에 알림이 발생하는지 살펴봅니다. 다음으로 [데모 테스트](monitoring-test-1/demo/test_demo.py)에서 실패한 요청이 메트릭과 트레이스에 어떻게 나타나는지 확인하세요. 로컬 Compose 실험과 AWS 확장 예제는 각각 별도 단계입니다.

[첫 실험 노트](../README.md) · [원본 커밋](../../SOURCES.md)
