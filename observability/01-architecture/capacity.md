# EC2 서버 2,000대의 모니터링 설계

가정은 서울 리전 한 곳, 3개 AZ, Linux EC2 2,000대, 한 조직이 운영하는 결제 서비스다. 운영자는 Grafana 한 곳에서 서비스와 리전을 선택해 장애를 조사한다. 당직 호출의 기준은 결제 성공률이고, 호스트 CPU·디스크·재시작 지표는 원인을 찾거나 용량 증설을 결정하는 데 쓴다. 아래 수치는 실측 전 설계 예산이다.

## 내 환경의 숫자로 비교하기

저장소 루트에서 Python 3으로 [용량 계산기](capacity.py)를 실행합니다. 첫 줄은 아래 표의 가정이고, 두 번째 줄은 호스트 수를 유지한 채 수집 간격을 5초로 줄이고 보관할 트레이스를 10%로 늘린 경우입니다.

```sh
python3 -B observability/01-architecture/capacity.py
python3 -B observability/01-architecture/capacity.py --interval 5 --sampling 0.10
```

| 항목 | 기본 설계 | 변경안 |
| --- | ---: | ---: |
| 중복 제거 전 샘플/초 | 266,667 | 800,000 |
| 하루 트레이스 입력 | 12.87 GiB | 64.37 GiB |
| 30일 압축 로그 | 4.83 TiB | 4.83 TiB |

두 변경을 함께 적용하면 수집기 전송량과 트레이스 저장량이 서로 다른 비율로 증가합니다. 한 번에 하나씩 변경하고 실제 사용량을 비교하세요. 호스트 수는 `--hosts`, 호스트당 시계열은 `--series`, 로그는 `--log-kib`, 전체 요청량은 `--rps`로 입력합니다. 평균 입력량을 기준으로 한 계산이며 복제 저장, 인덱스, 재시도와 장애 시 여유분은 별도로 산정합니다.

## 용량을 먼저 계산한다

| 입력 가정 | 계산 결과 | 구축 시 확인할 값 |
| --- | --- | --- |
| 호스트당 node_exporter 활성 시계열 1,000개, 수집 주기 15초 | 200만 활성 시계열, 초당 약 13.3만 샘플, 하루 115.2억 고유 샘플 | 실제 NIC·마운트 수와 제외할 collector, 앱·AWS 지표까지 더한 활성 시계열 |
| 4개 샤드, 샤드마다 다른 AZ에 복제본 2개 | 프로세스 8개, 평균 1개당 500대·초당 3.33만 샘플. 두 복제본의 중복 제거 전 총 전송량은 초당 약 26.7만 샘플 | 평균 외에 가장 큰 샤드의 WAL 증가량, CPU, 수집 주기 초과, AMP의 수집·활성 시계열 쿼터 |
| 호스트당 원본 로그 평균 4 KiB/s, 순간 피크 3배 | 전체 평균 7.81 MiB/s, 피크 23.44 MiB/s, 원본 하루 약 659 GiB | AZ 한 곳 중단 시 남은 두 AZ가 피크를 처리하는지, 429/503, 미전송 시간 |
| 로그 보관 30일, 압축률 4:1 가정 | 압축 데이터 약 4.83 TiB | 인덱스, WAL, 비현재 버전, 백업, API 요청, AZ 간 전송·조회 비용을 별도 계상 |
| 서비스 전체 초당 요청 2,000건, 트레이스 2% 보존, 건당 8 span·span당 500 B | 초당 320 span, 하루 약 12.9 GiB의 비압축 입력 | 오류 우선 샘플링 시 장애 중 보존율, span 크기 분포, 7일 보관 실제 S3 점유량 |

서비스 오류율은 **샘플링 전에** 전체 요청 카운터로 계산한다. 시계열 1,000개에 사용자 ID나 요청 경로 원문, trace ID가 붙으면 이 예산은 성립하지 않는다. 서비스명·환경·리전은 공통 속성으로 정하고, 개별 요청 식별자는 로그 본문·트레이스에 둔다. 알림 규칙은 인스턴스별 백분율의 단순 평균 대신 서비스별 실패 건수 합을 전체 요청 건수 합으로 나눈다.

## 데이터를 어디로 보내는가

```text
EC2 × 2,000       수집·전송                             저장·조회
node_exporter <── Prometheus 4 shards × 2 AZ replicas ──SigV4 remote_write──> AMP
journald ── Alloy ─┐
app ── OTLP/HTTP ──┴─> 내부 NLB:443 ─> AZ별 NGINX ┬─> Loki distributor/ingester ─> S3 logs
                                                 └─> OTLP receiver/Tempo ────> S3 traces

운영자 ── SSO ──> Grafana ──> AMP / Loki query frontend / Tempo query frontend
                  AMP 규칙 평가 ──> 관리형 Alertmanager ──> SNS ──> 당직·티켓 경로
                  S3 버킷 2개 ──> AWS Backup vault
```

- **메트릭**은 EC2 태그로 타깃을 찾고 안정적인 instance ID로 샤드를 정한다. 같은 샤드의 두 수집기가 같은 집합을 읽는다. `cluster`는 샤드마다 고유하고 `__replica__`는 쌍 안에서 다르게 설정해야 AMP가 올바르게 중복 제거한다. 메트릭을 스크레이프하는 호스트 앞에 LB를 두면 매번 다른 대상을 읽을 수 있으므로 개별 EC2 주소에 직접 연결한다. Grafana의 AMP 데이터 소스에는 읽기 역할을, 수집기에는 쓰기 역할을 준다. [서버 수집 구성](fleet/README.md)
- **로그·트레이스 쓰기**는 호스트 수나 ASG 교체와 무관한 private DNS 하나로 받는다. NLB는 정상 프록시에 연결하고, NGINX는 경로와 테넌트를 처리한다. Loki는 분산 배포에서 distributor·ingester와 조회 경로를 따로 증설한다. 여러 AZ에 걸친 ingester 복제와 영속 WAL을 먼저 확인한다. Tempo는 쓰기·읽기 컴포넌트를 분리하고 S3에 블록을 보관한다. 여기서 제공하는 로컬 실험은 단일 백엔드를 사용하며 프록시 뒤 OTLP 수집기 두 대의 전환을 관찰한다. [AWS 게이트웨이 구축](gateway/README.md) · [Loki 분산 설치](https://grafana.com/docs/loki/latest/setup/install/helm/install-microservices/) · [Tempo 2.10 구성 예제](https://github.com/grafana/tempo/tree/v2.10.10/example)
- **조회**는 수집용 포트와 경로를 분리한다. 멀티테넌시를 켠 Loki·Tempo에는 인증된 조회 프록시나 Grafana 데이터 소스에서 쓰기와 동일한 `X-Scope-OrgID: platform`을 설정한다. 긴 시간 범위의 로그 조회에는 테넌트별 병렬도와 조회 한도를 둔다. 최소 권한으로 데이터 소스에 연결하고 조직·환경 경계를 넘으면 서비스 계정과 테넌트를 분리한다. 요청 ID를 전체 기간에서 검색하기 전에 대시보드의 서비스와 장애 시각을 탐색 조건으로 넘긴다.

## 메트릭 저장소 선택

| 후보 | 이 시나리오에서 고르는 조건 | 먼저 확인할 것 |
| --- | --- | --- |
| 로컬 Prometheus | 팀이 SLI와 경보 규칙을 빠르게 고쳐 보는 첫 실험 | 단일 디스크의 보관 기간과 수집 중단 시 조회 공백 |
| Amazon Managed Service for Prometheus(AMP) | AWS 한 리전에서 자체 메트릭 저장 클러스터 운영을 줄이는 기준안 | 실제 샘플량, SigV4·VPC endpoint, 수집/조회 쿼터, 쿼리당 처리량. [AWS 쿼터](https://docs.aws.amazon.com/prometheus/latest/userguide/AMP_quotas.html) |
| Grafana Mimir | 자체 멀티테넌트 메트릭 저장소와 S3 기반 장기 보관이 필요할 때 | ingester·querier·compactor 운영과 배포 모드별 의존성. [Mimir 아키텍처](https://grafana.com/docs/mimir/latest/get-started/about-grafana-mimir-architecture/) |
| VictoriaMetrics | Prometheus remote write를 받아 자체 디스크 기반 저장 비용과 조회 성능을 검증할 때 | vminsert·vmstorage·vmselect 자원, 디스크 복제, 장애 시 부분 조회와 중복 제거 설정. [VictoriaMetrics 클러스터](https://docs.victoriametrics.com/victoriametrics/cluster-victoriametrics/) |

Grafana 스택에서 흔히 쓰는 LGTM은 Loki·Grafana·Tempo·Mimir를 가리킨다. 여기서는 메트릭 저장소를 교체할 수 있도록 대시보드와 경보 기준을 PromQL로 유지한다. 비교 실험에서는 같은 수집 데이터를 보내고 동일한 6시간·7일 쿼리 세트를 재생해 쓰기 지연, 조회 p95, 보관 비용, 노드 한 대 복구 시 작업 시간을 기록한다. 관리형 비용과 자체 운영 인건비·백업 비용도 같은 표에 넣는다.

## 구축과 승격 순서

1. **로컬에서 데이터 경로와 경보를 확인한다.** 정상, 단발 오류, 4분 장애, 복구를 재현한다. 다음으로 프록시 뒤 수집기 하나를 중단하고 새 trace ID가 조회되는지, 로그 청크와 트레이스 블록이 버킷에 생기는지 확인한다. [기본 실험](../08-lab/README.md) · [오브젝트 스토리지 실험](../08-lab/deploy/object-store/README.md)
2. **AWS 저장·수집 경로를 준비한다.** S3와 백업 vault를 만들고 AMP workspace를 준비한다. S3 버킷과 역할을 각 백엔드에 연결하고, Loki·Tempo의 쓰기/조회 서비스 DNS를 발급한다. NGINX ASG와 NLB를 연결한다. 외부 의존성은 기존 VPC·private subnet, 인증서, DNS, 역할, 실제 백엔드와 ASG 서버다. 제공한 Terraform의 생성 범위는 S3·백업·관련 IAM 및 NLB·SG 규칙·private DNS·ASG 연결이다. [저장 계층](aws/README.md) · [게이트웨이](gateway/README.md)
3. **20 → 200 → 1,000 → 2,000대로 늘린다.** 매 단계에 세 AZ와 서로 다른 서비스 유형을 포함한다. 인벤토리와 발견된 타깃 수가 일치하는지 확인하고, 24시간 동안 수집 누락, 로그 지연, active series, 저장 증가량을 기록한다. 실측값으로 위 표를 다시 계산한 뒤 다음 단계로 진행한다. 2,000대라는 가정만으로 EC2 인스턴스 유형이나 필요한 디스크 크기는 결정할 수 없다.
4. **운영 알림을 승격한다.** 호스트 수집 설정의 `ec2-node` 잡은 결제 요청을 측정하지 않는다. 계측된 앱의 메트릭 엔드포인트를 별도 `checkout` 잡으로 수집하고, 실습용 메트릭 이름과 라벨을 운영 카운터에 맞춘다. AMP에서 성공 건수와 합성 실패 1건의 증가를 확인한 뒤 운영용 시간 창을 적용한 규칙 그룹을 배포한다. 30일 SLO라면 1시간·5분 두 창에서 14.4배 소진, 6시간·30분 두 창에서 6배 소진을 호출 후보로 시작한다. 느린 소진과 디스크 증설은 티켓, 단일 호스트 CPU 상승은 대시보드로 보낸다. 페이지에는 고객 영향, 담당 팀, 대시보드, 최근 배포와 복구 절차를 연결한다. 같은 사건을 AMP와 Grafana 양쪽에서 호출하지 않도록 팀마다 규칙 소유자를 정한다. [SLO 경보 설계](https://sre.google/workbook/alerting-on-slos/) · [Alertmanager 그룹화](https://prometheus.io/docs/alerting/latest/alertmanager/)

## 장애와 복구의 합격 기준

| 훈련 | 관찰 및 합격 기준 |
| --- | --- |
| 스크레이퍼 1대 또는 AZ 1곳 중단 | 다른 AZ의 동일 샤드가 수집을 계속한다. AMP에서 샤드별 타깃 수와 시계열 공백을 확인하고 단일 incident에 중복 페이지가 없는지 본다. |
| 프록시 수집기 1대 중단 | 새 요청이 남은 수집기로 전환되고 같은 ID로 조회된다. 송신 실패·드롭, 429/503, 가장 오래 밀린 데이터의 나이를 함께 측정한다. |
| 로그 또는 메트릭 백엔드 1시간 지연 | 호스트 로그 원본·수집기 WAL/큐의 사용량을 본다. 로그 피크 기준 호스트당 원본 약 42 MiB/h에 여유를 더해 보관한다. 전송 재개 후 마커의 누락·중복을 센다. 원본 보관만으로 자동 재전송이 보장되지는 않으므로 실제 에이전트의 재시도 한도와 재처리 절차를 검증한다. |
| 버킷 객체 삭제 또는 손상 | 최근 단일 객체는 S3 버전으로 복구한다. 대량 손상은 완료된 AWS Backup 복구 지점에서 **별도 버킷**으로 복원하고 격리된 Loki·Tempo에서 알려진 로그와 trace ID를 조회한다. 인덱스와 데이터가 같은 시점에 복원됐는지 확인한다. [복구 절차](aws/README.md) |
| 모니터링 스택 자체 중단 | 독립된 경로에서 합성 결제와 알림 heartbeat의 미도착을 감시한다. `up=0`은 스크레이프 실패이고 결제 실패율을 측정한 값과 구별한다. |

백업의 첫 목표는 완료된 로그·트레이스 복구 지점의 나이 24시간 이내다. 일간 스케줄의 실행 지연·소요 시간까지 포함해 실제 RPO를 측정한다. RTO는 대표 하루치 복원과 실제 조회까지 걸린 시간으로 정한다. 현재 백업은 같은 계정·리전에 있다. 계정 상실이나 리전 재해가 요구 범위에 들어오면 별도 계정·리전 vault 복제와 그 사본의 복원 훈련이 추가로 필요하다. AMP에 쓴 메트릭, S3에 아직 도착하지 않은 WAL과 큐, Grafana 운영 DB는 이 S3 백업의 대상에서 제외된다. 대시보드와 규칙 원본은 버전 관리하고 운영 Grafana DB는 별도 DB 스냅샷과 복원 훈련을 설계한다.
