# 모니터링과 관측성

[전체 목차](../../README.md) · [원본 커밋](../../SOURCES.md)

| 학습 순서 | 실습에서 다루는 내용 | 자료 |
| --- | --- | --- |
| 1. [monitoring-test-1](monitoring-test-1/README.md) | 결제 실패를 메트릭, 로그, 트레이스로 추적하는 통합 실험 | [문서](monitoring-test-1/docs/) · [검사](monitoring-test-1/checks/) · [데모](monitoring-test-1/demo/) |
| 2. [prometheus-practice](prometheus-practice/README.md) | 스크레이핑, PromQL, 규칙과 알림 | [문서](prometheus-practice/docs/README.md) · [실습 파일](prometheus-practice/ops/README.md) · [원본 가이드](prometheus-practice/assistant-guide.md) |
| 3. [grafana-practice](grafana-practice/README.md) | 대시보드, 데이터 소스, SLO와 온콜 | [문서](grafana-practice/docs/README.md) · [실습 파일](grafana-practice/ops/README.md) · [원본 가이드](grafana-practice/assistant-guide.md) |
| 4. [alloy-practice](alloy-practice/README.md) | River 구성, Kubernetes 디스커버리와 수집 파이프라인 | [문서](alloy-practice/docs/README.md) · [실습 파일](alloy-practice/ops/README.md) · [원본 가이드](alloy-practice/assistant-guide.md) |
| 5. [opentelemetry-practice](opentelemetry-practice/README.md) | Collector와 계측, 신호의 처리 및 전송 | [문서](opentelemetry-practice/docs/README.md) · [실습 파일](opentelemetry-practice/ops/README.md) · [원본 가이드](opentelemetry-practice/assistant-guide.md) |
| 6. [loki-practice](loki-practice/README.md) | 로그 수집, 레이블 설계와 LogQL | [문서](loki-practice/docs/README.md) · [실습 파일](loki-practice/ops/README.md) · [원본 가이드](loki-practice/assistant-guide.md) |
| 7. [mimir-practice](mimir-practice/README.md) | 멀티 테넌트 메트릭 장기 저장과 규칙 관리 | [문서](mimir-practice/docs/README.md) · [실습 파일](mimir-practice/ops/README.md) · [원본 가이드](mimir-practice/assistant-guide.md) |
| 8. [victoriametrics-practice](victoriametrics-practice/README.md) | 시계열 데이터 수집, 분산 저장과 쿼리 | [문서](victoriametrics-practice/docs/README.md) · [실습 파일](victoriametrics-practice/ops/README.md) · [원본 가이드](victoriametrics-practice/assistant-guide.md) |

## 알림에서 요청까지

[알림 규칙 테스트](monitoring-test-1/monitoring/prometheus/rules.test.yml)에서 어떤 조건에 알림이 발생하는지 살펴봅니다. 다음으로 [데모 테스트](monitoring-test-1/demo/test_demo.py)에서 실패한 요청이 메트릭과 트레이스에 어떻게 나타나는지 확인하세요. 로컬 Compose 실험과 AWS 확장 예제는 각각 별도 단계입니다.
