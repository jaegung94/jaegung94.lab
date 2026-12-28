# jaegung94.lab

[외부 자료의 출처·라이선스·변경 고지](THIRD_PARTY_NOTICES.md)

서버 한 대에서 시작해 클라우드 인프라를 만들고, 서비스가 느려졌을 때 원인을 찾는 과정을 실습합니다. 주제별 목차에서 설명과 실행 예제를 함께 찾아볼 수 있습니다.

## 먼저 해 볼 실습

| 해 보고 싶은 일 | 시작할 곳 | 확인할 결과 |
| --- | --- | --- |
| Python으로 서비스 목록 정리하기 | [컬렉션 예제](labs/foundations/python-practice/ops/examples/03_collections.py) | 중복 없는 목록과 서비스별 개수 |
| 여러 서비스가 인프라를 나누는 방식 이해하기 | [Terraform 저장소 예제](labs/cloud/terraform-test-1/README.md) | 계정과 네트워크를 공유하는 서비스별 배포 단위 |
| 결제 오류 한 건의 원인 추적하기 | [모니터링 실험실](labs/observability/monitoring-test-1/README.md) | 메트릭에서 로그와 트레이스로 이어지는 단서 |

### 클라우드 연결 없이 확인하기

Python 3.11 이상에서 이 저장소 최상단을 기준으로 실행합니다. 아래 테스트는 임시 파일과 모의 HTTP 응답을 사용합니다.

```sh
python3 -B labs/foundations/python-practice/ops/examples/03_collections.py
python3 -B labs/cloud/terraform-test-1/scripts/catalog.py
python3 -B -m unittest discover -s labs/observability/monitoring-test-1/demo -v
```

## 주제별 목차

| 주제 | 실습 |
| --- | --- |
| [기초와 개발 도구](labs/foundations/README.md) | [cs](labs/foundations/cs-basic/README.md), [linux](labs/foundations/linux-basic/README.md), [git](labs/foundations/git-basic/README.md), [python](labs/foundations/python-practice/README.md), [devops](labs/foundations/devops-basic/README.md) |
| [AI 개발 도구](labs/ai-tools/README.md) | [claude](labs/ai-tools/claude-basic/README.md), [codex](labs/ai-tools/codex-basic/README.md) |
| [AWS와 인프라 자동화](labs/cloud/README.md) | [aws](labs/cloud/aws-basic/README.md), [architecture](labs/cloud/architecture-basic/README.md), [terraform](labs/cloud/terraform-practice/README.md), [terraform-test-1](labs/cloud/terraform-test-1/README.md), [ansible](labs/cloud/ansible-practice/README.md), [nvidia](labs/cloud/nvidia-basic/README.md) |
| [컨테이너와 Kubernetes](labs/containers/README.md) | [docker](labs/containers/docker-practice/README.md), [k8s](labs/containers/k8s-basic/README.md), [helm](labs/containers/helm-practice/README.md), [harbor](labs/containers/harbor-practice/README.md), [karpenter](labs/containers/karpenter-practice/README.md), [keda](labs/containers/keda-practice/README.md), [kyverno](labs/containers/kyverno-practice/README.md) |
| [네트워크와 애플리케이션 서버](labs/networking/README.md) | [nginx](labs/networking/nginx-practice/README.md), [haproxy](labs/networking/haproxy-practice/README.md), [tomcat](labs/networking/tomcat-practice/README.md), [cilium](labs/networking/cilium-practice/README.md), [istio](labs/networking/istio-practice/README.md) |
| [데이터 저장과 메시징](labs/data/README.md) | [etcd](labs/data/etcd-practice/README.md), [redis](labs/data/redis-practice/README.md), [kafka](labs/data/kafka-practice/README.md), [elasticsearch](labs/data/elasticsearch-practice/README.md) |
| [모니터링과 관측성](labs/observability/README.md) | [monitoring-test-1](labs/observability/monitoring-test-1/README.md), [prometheus](labs/observability/prometheus-practice/README.md), [grafana](labs/observability/grafana-practice/README.md), [alloy](labs/observability/alloy-practice/README.md), [opentelemetry](labs/observability/opentelemetry-practice/README.md), [loki](labs/observability/loki-practice/README.md), [mimir](labs/observability/mimir-practice/README.md), [victoriametrics](labs/observability/victoriametrics-practice/README.md) |

## 실습할 때

- 각 원본 안내서의 ‘저장소 루트’는 `labs/<주제>/<원본 이름>/`을 뜻합니다. 폴더를 옮겨도 예제 사이의 상대 경로를 유지하세요.
- [공용 자료](shared/README.md)에서 문서 양식과 서버 설치 보조 스크립트를 찾을 수 있습니다. [출처와 변경 사항](SOURCES.md)에 원본 커밋과 통합 기준을 정리했습니다.
- `REPLACE_ME`, `CHANGE_ME`, 꺾쇠로 감싼 값은 입력 자리입니다. 로컬에서만 값을 주입하세요. 실습용 비밀 파일과 Terraform 상태를 Git에 추가하지 마세요.
- 배포, 리소스 삭제, 원격 설치 명령은 환경에 따라 비용과 서비스 중단을 일으킬 수 있습니다. 계정과 대상을 확인하고 격리한 실습 환경에서 단계별로 실행하세요.
