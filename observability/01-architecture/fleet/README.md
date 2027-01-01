# EC2 Linux 2,000대 수집

한 계정과 한 리전의 운영 VPC에서 systemd를 사용하는 Linux 서버 2,000대가 대상이다. 각 호스트에서 Node Exporter가 메트릭을 제공하고 Alloy가 지정한 애플리케이션 유닛과 커널 journal을 전송한다. 호스트 메트릭에는 CPU, 메모리, 파일시스템, 디스크, 네트워크가 포함된다. 결제 실패율처럼 서비스에서만 측정할 수 있는 지표는 별도로 애플리케이션을 계측한다.

## 수집 경로와 권한

| 출발지 | 목적지 | 접근 범위 |
|---|---|---|
| 전용 스크레이퍼 EC2 8대 | 노드의 사설 IP, TCP 9100 | 노드 SG에서 스크레이퍼 SG만 허용한다. Node Exporter는 스크레이퍼 전용 클라이언트 CA를 검증한다. 서버 인증서 SAN에 해당 노드의 사설 IP를 넣는다. |
| 스크레이퍼 EC2 | EC2 API, AMP 워크스페이스, 리전 STS, HTTPS 443 | 프라이빗 서브넷에서 EC2, `aps-workspaces`, STS 인터페이스 엔드포인트와 Private DNS를 사용한다. 엔드포인트 SG에서 스크레이퍼 SG를 허용하고 리전 STS를 사용한다. |
| 호스트 Alloy | 사설 Loki 수집 게이트웨이, HTTPS 443 | 사설 DNS가 내부 NLB를 가리킨다. NLB SG가 호스트의 수집용 SG를 허용하고 ACM 인증서가 DNS 이름과 일치해야 한다. OS 신뢰 저장소에 인증서 체인의 CA가 필요하다. 게이트웨이가 쓰기 경로만 허용하고 Loki 테넌트 `platform`을 지정한다. |
| 계측한 앱의 SDK | 같은 사설 게이트웨이의 `/v1/traces`, HTTPS 443 | OTLP/HTTP로 중앙 수집기에 전달한다. SDK에 서비스 이름을 설정하고 로그에 trace ID를 함께 기록한다. |

스크레이퍼 전용 EC2 인스턴스 프로파일에 아래 정책의 계정·리전·워크스페이스를 대입한다. EC2 신뢰 주체는 `ec2.amazonaws.com`이다. Role 자격 증명은 IMDSv2로 공급한다. Node Exporter와 호스트 로그 전송은 이 IAM 권한을 사용하지 않는다. 실제 질의와 규칙 관리는 별도 역할로 분리한다. [Prometheus EC2 SD](https://prometheus.io/docs/prometheus/latest/configuration/configuration/#ec2_sd_config) · [AMP SigV4](https://docs.aws.amazon.com/prometheus/latest/userguide/AMP-onboard-ingest-metrics-remote-write-EC2.html) · [AMP VPC 엔드포인트](https://docs.aws.amazon.com/prometheus/latest/userguide/AMP-and-interface-VPC.html)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["ec2:DescribeInstances", "ec2:DescribeAvailabilityZones"],
      "Resource": "*",
      "Condition": {"StringEquals": {"aws:RequestedRegion": "ap-northeast-2"}}
    },
    {
      "Effect": "Allow",
      "Action": "aps:RemoteWrite",
      "Resource": "arn:aws:aps:ap-northeast-2:123456789012:workspace/ws-00000000-0000-0000-0000-000000000000"
    }
  ]
}
```

## AMP 워크스페이스 준비

배포 담당자가 AWS CLI v2와 워크스페이스 생성 권한으로 실행하는 예시다. 먼저 대상 계정과 리전을 확인한다. 기존 워크스페이스를 사용할 때는 목록에서 ID를 선택해 조회 단계로 이동한다. 새 워크스페이스를 만들 때는 같은 생성 요청에 같은 `client-token`을 사용하고 반환된 ID를 배포 인벤토리에 보관한다. [워크스페이스 생성](https://docs.aws.amazon.com/cli/latest/reference/amp/create-workspace.html) · [준비 상태 대기](https://docs.aws.amazon.com/cli/latest/reference/amp/wait/workspace-active.html) · [엔드포인트 조회](https://docs.aws.amazon.com/cli/latest/reference/amp/describe-workspace.html)

```bash
fleet_region=ap-northeast-2
aws sts get-caller-identity --query Account --output text
aws amp list-workspaces --region "$fleet_region" --alias fleet-prod \
  --query 'workspaces[].{ID:workspaceId,Status:status.statusCode}' --output table
```

```bash
# 새 워크스페이스를 배포할 때 한 번 실행
fleet_workspace=$(aws amp create-workspace --region "$fleet_region" --alias fleet-prod \
  --client-token fleet-prod-ap-northeast-2-v1 --query workspaceId --output text)
aws amp wait workspace-active --region "$fleet_region" --workspace-id "$fleet_workspace"
aws amp describe-workspace --region "$fleet_region" --workspace-id "$fleet_workspace" \
  --query 'workspace.{ARN:arn,ID:workspaceId,Endpoint:prometheusEndpoint,Status:status.statusCode}'
python3 observability/01-architecture/fleet/fleet.py render --out /tmp/fleet-configs \
  --region "$fleet_region" --workspace "$fleet_workspace"
```

설정에 생성되는 쓰기 URL은 `https://aps-workspaces.<region>.amazonaws.com/workspaces/<id>/api/v1/remote_write`다. 데이터 API 호출에는 서비스 이름 `aps`와 워크스페이스 리전의 SigV4 서명이 필요하다. Prometheus의 `sigv4` 블록이 스크레이퍼 역할로 서명한다.

## 스크레이퍼 배치 및 구성 생성

스크레이퍼는 60초마다 `Environment=prod`, `Monitoring=enabled` 태그가 붙은 running 인스턴스를 조회한다. 선택 기준은 opt-in 태그이므로 설치가 완료된 Linux 호스트에만 태그를 붙인다. 인스턴스 ID의 Prometheus `hashmod`를 4로 나눈 결과가 각 프로세스의 샤드 번호와 일치하면 그 노드를 15초마다 수집한다. 같은 샤드의 두 복제본은 동일한 대상을 수집한다. AMP의 HA 단위인 `cluster`에는 샤드 번호를 넣고 `__replica__`로 a/b를 구분한다. 이렇게 하면 AMP가 다른 샤드의 정상 데이터를 중복으로 제거하는 사고를 막을 수 있다. [AMP HA 중복 제거](https://docs.aws.amazon.com/prometheus/latest/userguide/AMP-ingest-dedupe.html) · [Prometheus hashmod 구현](https://github.com/prometheus/prometheus/blob/main/model/relabel/relabel.go)

| 샤드 | 복제본 a | 복제본 b |
|---|---|---|
| 0 | AZ 1 | AZ 2 |
| 1 | AZ 2 | AZ 3 |
| 2 | AZ 3 | AZ 1 |
| 3 | AZ 2 | AZ 1 |

AZ 1~3은 계정에서 사용하는 세 개의 실제 AZ로 치환한다. 같은 샤드의 두 복제본은 다른 인스턴스와 AZ에 배치한다. 리샤딩은 클러스터 레이블과 소유권을 바꾸므로 기존 배포와 새 배포의 중복 전송 기간과 대시보드 집계 범위를 함께 정하고 진행한다.

저장소 루트에서 Python 3.8 이상으로 실행한다. 아래 workspace ID는 설정 렌더링용 예시다. 실제 배포 때는 AMP 워크스페이스의 값을 사용한다.

```bash
python3 observability/01-architecture/fleet/fleet.py render --out /tmp/fleet-configs \
  --region ap-northeast-2 --workspace ws-00000000-0000-0000-0000-000000000000
python3 observability/01-architecture/fleet/fleet.py inventory
python3 -m unittest discover -s observability/01-architecture/fleet -v
```

합성 인스턴스 ID 2,000개의 샤드별 결과는 476, 517, 504, 503대다. 각 노드는 한 HA 쌍에만 속하고, 전체 8개 프로세스 기준으로 15초에 4,000번 스크레이프한다. 실제 배포 시에는 위와 같은 태그 조건으로 조회한 인스턴스 ID를 한 줄에 하나씩 파일에 넣고 `python3 observability/01-architecture/fleet/fleet.py inventory --file hosts.txt`로 편차를 확인한다. 노드당 노출 시계열 수가 다른 경우 타깃 수의 균형과 샘플 처리량의 균형이 다를 수 있다.

각 스크레이퍼에 릴리스 체크섬을 검증한 동일 버전의 `prometheus`, `promtool` 바이너리를 설치한다. 이 예제는 Prometheus 3.x와 일반 AWS 상용 파티션을 사용한다. 아래는 0번 샤드의 a 복제본이다. 구성 관리 도구가 TLS 파일을 `/etc/prometheus/pki/`에 배치하고 `prometheus` 시스템 계정에 읽기 권한을 준다. 계정·바이너리를 먼저 준비한 뒤 설정을 검사하고 서비스를 시작한다. 서버 CA와 전용 클라이언트 인증서·키 파일명은 템플릿의 `tls_config`를 따른다.

```bash
getent passwd prometheus >/dev/null || sudo useradd --system --user-group --no-create-home prometheus
sudo install -m 0755 /opt/fleet-artifacts/prometheus /opt/fleet-artifacts/promtool /usr/local/bin/
sudo install -d /etc/prometheus
sudo install -m 0644 /tmp/fleet-configs/shard-0-a.yml /etc/prometheus/prometheus.yml
sudo -u prometheus /usr/local/bin/promtool check config /etc/prometheus/prometheus.yml
sudo install -m 0644 observability/01-architecture/fleet/host/prometheus-fleet.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now prometheus-fleet.service
curl -fsS http://127.0.0.1:9090/-/ready
```

전용 EBS 볼륨을 `/var/lib/prometheus`에 마운트하고 서비스 계정에 쓰기 권한을 준다. 예제는 로컬 TSDB를 6시간 보존한다. remote write는 WAL을 사용하므로 장기 단절 후 재전송 가능 시간은 별도로 리허설해야 한다. 스크레이퍼의 9090은 루프백으로만 열며 운영에서 SSM 포트 포워딩으로 확인할 수 있다.

## 노드 설치

배포 단위는 Launch Template/AMI와 SSM State Manager이다. x86_64/arm64별로 Node Exporter 릴리스 압축을 공식 체크섬과 대조해 풀고 Alloy는 서명이 검증된 RPM 또는 DEB를 사용한다. 승인한 버전과 체크섬을 AMI 빌드에 고정한다. 아래 명령은 사내 아티팩트 미러에서 스테이징한 파일과 기본 Alloy systemd 패키지를 가정한다. [Node Exporter 설치](https://prometheus.io/docs/guides/node-exporter/) · [Alloy Linux 패키지](https://grafana.com/docs/alloy/latest/set-up/install/linux/)

Amazon Linux 2023 등 RPM 기반 호스트에서는 `sudo dnf install /opt/fleet-artifacts/alloy.rpm`으로 패키지를 설치한다. Debian 계열에서는 대응하는 `.deb` 로컬 패키지를 사용한다.

1. `node_exporter` 시스템 계정과 그룹을 생성하고 Node Exporter를 설치한다. PKI 자동화에서 각 노드의 IP SAN이 들어간 인증서와 키를 **인스턴스별로** 발급한다. 노드 교체·IP 변경 때 다시 발급하며 만료 전 회전한다. 개인 키는 `root:node_exporter`, 모드 `0640`으로 둔다. `scraper-ca.pem`은 스크레이퍼 인증서만 발급하는 CA다. [Exporter TLS 설정](https://github.com/prometheus/exporter-toolkit/blob/master/docs/web-configuration.md)

   ```bash
   getent passwd node_exporter >/dev/null || sudo useradd --system --user-group --no-create-home node_exporter
   sudo install -m 0755 /opt/fleet-artifacts/node_exporter /usr/local/bin/node_exporter
   sudo install -d /etc/node_exporter/pki
   sudo install -m 0644 observability/01-architecture/fleet/host/web.yml /etc/node_exporter/web.yml
   sudo install -m 0644 observability/01-architecture/fleet/host/node-exporter.service /etc/systemd/system/
   # PKI 배포 완료 후
   sudo systemctl daemon-reload
   sudo systemctl enable --now node-exporter.service
   ```

2. 패키지의 `alloy` 사용자, `systemd-journal` 그룹, 재시작 후에도 유지되는 journald와 Alloy 데이터 디렉터리를 준비한다. 애플리케이션이 stdout/stderr를 journald로 보내고 JSON 로그에서 자격 증명과 개인정보를 제거하도록 설정한다. `/etc/alloy/fleet.env`의 호스트 ID와 AZ는 인스턴스 시작 시 IMDSv2 identity document 또는 배포 인벤토리에서 주입한다. 이미지에 고정한 값을 복제하면 장애 호스트를 구분할 수 없다. `APP_UNIT`과 `SERVICE_NAME`은 해당 서버의 실제 유닛과 서비스 카탈로그 이름이다.

   ```ini
   EC2_INSTANCE_ID=i-0123456789abcdef0
   EC2_AZ=ap-northeast-2a
   APP_UNIT=checkout.service
   SERVICE_NAME=checkout
   LOKI_PUSH_URL=https://ingest.ops.internal/loki/api/v1/push
   ```

   ```bash
   sudo install -d /etc/systemd/system/alloy.service.d
   sudo install -m 0644 observability/01-architecture/fleet/host/alloy-env.conf /etc/systemd/system/alloy.service.d/fleet.conf
   sudo install -m 0644 observability/01-architecture/fleet/host/config.alloy /etc/alloy/config.alloy
   sudo -u alloy sh -c 'set -a; . /etc/alloy/fleet.env; alloy validate /etc/alloy/config.alloy'
   sudo systemctl daemon-reload
   sudo systemctl enable alloy
   sudo systemctl restart alloy
   ```

   Alloy는 앱 유닛과 커널 로그를 분리하고 `environment`, `az`, `service_name` 및 machine-id를 해시한 16개 `stream_group`으로 스트림을 나눈다. 호스트마다 OS machine-id가 고유해야 한다. EC2 인스턴스 ID는 structured metadata로 보존하고 trace ID는 앱 로그 본문에 둔다. Loki에서 TSDB v13 이상 및 structured metadata 허용 설정이 필요하다. 조회 예시는 `{service_name="checkout",environment="prod"} | instance="i-0123456789abcdef0" | json`이다. journal 커서의 영속화, 첫 시작 시 최대 1시간 조회, 전송 재시도 소진 후 로그 유실 가능성을 고려해 단절 실험에서 실제 복구 범위를 확인한다. [Alloy journal 입력](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.journal/) · [Loki structured metadata](https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/)

## 배포와 장애 훈련

1. 각 AZ에서 카나리 1대를 먼저 설치한다. 수집 인증서를 가진 스크레이퍼에서 `curl --cacert /etc/prometheus/pki/node-ca.pem --cert /etc/prometheus/pki/client.pem --key /etc/prometheus/pki/client.key https://PRIVATE_IP:9100/metrics`로 샘플을 확인한 뒤 노드에 opt-in 태그를 붙인다. 일반 워크로드 SG에서는 이 포트가 닫혀 있어야 한다.
2. 디스커버리 주기 두 번 뒤 스크레이퍼의 `/api/v1/targets?state=active`에서 각 ID가 동일 샤드의 두 복제본에만 나타나는지 확인한다. AMP에서 `count by (cluster) (up{job="ec2-node",environment="prod"})`로 인벤토리와 비교한다. `sum(up{job="ec2-node"} == bool 0)`은 발견됐지만 스크레이프에 실패한 수다. 태그가 빠진 호스트는 `up`에서 사라지므로 별도로 ASG/자산 목록과 차집합을 대조한다.
3. 서비스에 식별 가능한 정상 로그 1건과 합성 오류 1건을 발생시킨다. Grafana에서 해당 AZ·서비스·인스턴스로 좁히고 trace ID로 실제 요청을 확인한다. 게이트웨이 응답 429/5xx, Alloy `loki_write_dropped_entries_total` 및 Loki의 거부 사유를 함께 확인한다.
4. 한 샤드의 현재 활성 복제본 하나를 카나리 환경에서 중단해 나머지 복제본의 AMP 인계 시간과 이때 `up`의 최대 샘플 간격을 기록한다. AMP 전송을 일시적으로 중단하는 실험에서는 로컬 큐·WAL 증가, 원복 후 지연 회복 여부를 확인한다. 수집기를 한 쌍씩 동시에 재시작하지 않는다.
5. 1% → 10% → 50% → 100% 순서로 opt-in 태그를 확대한다. 단계마다 `scrape_duration_seconds`와 8초 제한의 여유, `scrape_samples_post_metric_relabeling`, 스크레이퍼 CPU/RSS·디스크, remote write 지연·전송 실패, Loki 수집량·거부량을 기록한다. 대상 수와 `up` 수의 차이 또는 재전송 지연이 계속 증가하면 그 단계에서 확대를 멈추고 직전 AMI/설정으로 복구한다.
