[jaegung94.lab](../../README.md) / [Observability](../README.md)

# 결제 장애와 복구 실습

결제 실패 한 건은 로그와 트레이스에 남지만 당직 호출까지 이어지지는 않습니다. 이번 실습에서는 같은 실패를 한 번만 보냈을 때와 4분간 반복했을 때를 비교합니다. [알림 조건](#알림이-울리는-기준)을 확인한 뒤 로그의 `trace_id`로 실패한 호출을 찾고, 정상 상태로 돌아왔을 때 복구 알림이 오는지 확인합니다.

| 점검 항목 | 실습 |
| --- | --- |
| 결제 장애 발생 → 알림 → 로그 → 실패한 트레이스 → 복구 알림 | [로컬 실험](#첫-장애를-재현하기) |
| EC2 메트릭 수집량, 보관 기간과 비용 산정 | [용량과 운영 설계](../01-architecture/capacity.md) |
| 호스트 메트릭·로그 설치, EC2 자동 발견, 샤드별 HA 수집 | [서버 수집 구성](../01-architecture/fleet/README.md) |
| 프록시 뒤 수집기 한 대 중지, S3 호환 버킷의 실제 데이터 확인 | [오브젝트 스토리지 실험](deploy/object-store/README.md) |
| AWS 내부 로드밸런서와 수집 경로 구성 | [NLB와 프록시](../01-architecture/gateway/README.md) |
| AWS 로그·트레이스 버킷, 역할, 백업, 복구 훈련 | [S3와 AWS Backup](../01-architecture/aws/README.md) |

## Docker 없이 먼저 확인하기

저장소 루트에서 아래 명령을 실행합니다. 첫 검사는 정상 응답과 503의 로그·트레이스 연결, 전송 형식을 확인합니다. 두 번째 검사는 합성 서버의 샤드 배정을 확인합니다. 실제 저장소 도착과 웹훅 전달은 다음 단계에서 살펴봅니다.

```sh
python3 -B -m unittest discover -s observability/08-lab/demo -v
python3 -B -m unittest discover -s observability/01-architecture/fleet -v
```

## 첫 장애를 재현하기

Docker Engine과 Compose v2를 준비하고 `observability/08-lab/`에서 실행한다. AWS 계정 없이 진행할 수 있다.

```sh
sh checks/config.sh
docker compose up -d
docker compose run --rm smoke
```

[checks/config.sh](checks/config.sh)는 설정과 알림 규칙의 테스트 시계열을 검사한다. `smoke`는 결제 실패를 한 건 발생시키고 **Prometheus의 5xx 카운터 증가, Loki의 오류 로그, 같은 trace ID로 찾은 Tempo의 실패 span**을 실제 백엔드 API에서 기다린다. 오류가 나면 실패한 단계를 출력하고 종료한다.

[Grafana 대시보드](http://localhost:3000/d/checkout-overview/)를 연다. 첫 로그인은 `admin` / `admin`이며 화면에서 새 비밀번호를 설정한다. 정상 부하는 초당 2건이다. 그래프가 한동안 비어 있으면 [Prometheus Targets](http://localhost:9090/targets)에서 `checkout`의 마지막 수집 시각을 확인한다. 5분간 기준선을 쌓은 다음, 터미널 두 개에서 다음 실험을 진행한다.

```sh
# 첫 번째 터미널에서 알림 도착을 관찰
docker compose logs -f --since 1m notification-sink

# 두 번째 터미널에서 정상 요청에 초당 2건의 실패 요청을 4분간 추가
docker compose exec -T traffic python /app/demo/traffic.py --url http://demo:8000 --mode incident --duration 240
```

1. 대시보드에서 초당 요청이 약 2건에서 4건으로 증가하고 5xx 비율이 약 50%로 오르는지 본다. p95 지연도 함께 오른다.
2. [Prometheus Alerts](http://localhost:9090/alerts)에서 `CheckoutErrorBudgetBurn`이 `pending`을 거쳐 `firing`이 되는지 본다. [Alertmanager](http://localhost:9093)에서 그룹을 확인하고 수신기 출력에서 `"status": "firing"`을 찾는다.
3. Grafana의 오류 로그 패널에서 한 행을 열어 원본 `trace_id`에서 추출한 **TraceID → Tempo에서 열기**를 선택한다. `GET /checkout` 안의 `payment.authorize`가 `payment_timeout`으로 끝난다. 서비스 전체의 오류율에서 개별 요청의 실패 지점까지 이어지는 경로다.
4. 4분이 지나면 실패 요청이 끝나고 정상 부하는 계속된다. 짧은 창에서 오류가 빠진 뒤 `resolved` 웹훅이 오는지 본다. 수집·평가 주기와 Alertmanager 그룹 갱신 때문에 상태가 바뀐 시각과 웹훅 도착 시각에는 차이가 있다.

실험을 마치면 `docker compose down`으로 중지한다. 데이터는 이름 있는 볼륨에 보관한다. 앱 단위 테스트는 Docker 없이 `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s demo -v`로 실행할 수 있다.

## 알림이 울리는 기준

가용성 목표를 **30일간 결제 요청의 99.9% 성공**으로 가정했다. 분모는 결제 요청이며 헬스체크와 메트릭 스크레이프는 제외한다. 허용 실패율 0.1%의 14.4배인 **1.44%**를 최근 1분과 5분 모두에서 초과하고, 최근 1분 추정 요청이 30건 이상이며, 이 조건이 2분간 지속될 때 페이지를 보낸다. 1분·5분은 실험 시간을 단축한 값이다. 운영에서의 14.4배 소진은 30일 예산의 약 2%를 1시간에 쓰는 속도다. [Google SRE의 SLO 경보 설계](https://sre.google/workbook/alerting-on-slos/)

| 상황 | 기대 결과 |
| --- | --- |
| 정상 부하 또는 10초짜리 오류 폭주 | 페이지 0건 |
| 두 인스턴스에 걸친 지속 10% 오류 | checkout 서비스 경보 1개, 회복 후 해제 |
| 분당 요청 6건이 모두 실패 | 표본 하한으로 페이지 억제. 저트래픽 핵심 경로에는 독립 합성 결제 점검 필요 |
| 모든 checkout 타깃 수집이 2분 이상 끊김 | 수집 중단 warning. 운영에서는 외부 사용자 경로 점검 결과와 함께 판단 |

위 조건은 [규칙 테스트](monitoring/prometheus/rules.test.yml)로 재생할 수 있다. 실제 데이터 경로는 다음과 같다.

```text
checkout /metrics ──scrape──> Prometheus ──rules──> Alertmanager ──webhook──> 로컬 수신기
checkout JSONL ──> Alloy ──> Loki       ┐
checkout spans ──OTLP/HTTP──> Tempo     ├── Grafana에서 함께 조회
                  Prometheus ───────────┘
```

로그 스트림에는 서비스명을 두고 요청마다 바뀌는 trace ID는 JSON 본문에 둔다. 이 데모는 요청마다 트레이스를 보낸다. 운영에서 샘플링을 도입하면 보존한 트레이스만 로그에서 열 수 있으므로 장애 조사 훈련에도 그 조건을 포함한다.

[장애 대응과 복구 기준](../07-operations/README.md) · [운영 환경 설계](../01-architecture/README.md)
