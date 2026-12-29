![jaegung94.lab — 실험용 고글을 쓰고 초록색 플라스크를 든 고양이와 서버가 있는 픽셀 연구실](.github/images/lab-cat.png)

# jaegung94의 인프라 실험실

“결제가 한 건 실패했는데, 어디서부터 봐야 할까?”

안녕하세요, **jaegung94**입니다. 서버를 운영하다 생긴 질문을 이곳에서 하나씩 풀어 봅니다. Python으로 서비스 목록을 정리한 이야기부터 결제 장애를 재현하는 실험과 서버 2,000대를 위한 모니터링 설계까지 모았습니다.

[첫 실험 고르기](labs/README.md)　·　[프로젝트 탐방](labs/projects/README.md)　·　[주제별 서가](#주제별-서가)　·　[실습 전 확인](#실습-전-확인)　·　[공용 자료](shared/README.md)

## 🧪 처음 오셨다면

**AWS 계정 없이** 시작할 수 있어요. 먼저 결과를 예상하고 실험 노트에서 해설을 펼쳐 보세요.

- **[같은 서비스가 두 번 보인다면?](labs/README.md#서비스-목록)**　Python으로 중복을 없앤 목록과 이름별 개수를 비교합니다.
- **[결제와 정산이 같은 VPC를 쓴다면?](labs/README.md#공유-네트워크)**　Terraform 설정에서 두 서비스가 함께 검증되는 조건을 찾습니다.
- **[서버 2,000대 중 1,980대만 확인됐다면?](labs/README.md#서버-자산-수집)**　Ansible 보고서와 자산 원장을 비교해 다시 조회할 서버를 찾습니다.
- **[결제 한 건이 503으로 끝났다면?](labs/README.md#결제-장애)**　로그와 트레이스를 연결해 어느 호출에서 시간이 초과됐는지 확인합니다.

## 주제별 서가

| 주제 | 실습 바로가기 |
| --- | --- |
| [프로젝트](labs/projects/README.md) | [AWS 네트워크와 EKS 설계](labs/projects/cloud-portfolio/README.md) · [시세 API와 알림 서비스](labs/projects/claude-driven-platform/README.md) · [블록체인 노드 운영](labs/projects/crypto-domain/README.md) |
| [기초와 개발 도구](labs/foundations/README.md) | [CS](labs/foundations/cs-basic/README.md) · [Linux](labs/foundations/linux-basic/README.md) · [Git](labs/foundations/git-basic/README.md) · [Python](labs/foundations/python-practice/README.md) · [CI/CD](labs/foundations/devops-basic/README.md) |
| [AI 개발 도구](labs/ai-tools/README.md) | [Claude](labs/ai-tools/claude-basic/README.md) · [Codex](labs/ai-tools/codex-basic/README.md) |
| [클라우드와 자동화](labs/cloud/README.md) | [AWS](labs/cloud/aws-basic/README.md) · [아키텍처](labs/cloud/architecture-basic/README.md) · [Terraform 모듈](labs/cloud/terraform-practice/README.md) · [저장소 설계](labs/cloud/terraform-test-1/README.md) · [Ansible 기초](labs/cloud/ansible-practice/README.md) · [서버 2,000대 운영](labs/cloud/ansible-test-1/README.md) · [NVIDIA GPU](labs/cloud/nvidia-basic/README.md) |
| [컨테이너와 배포](labs/containers/README.md) | [Docker](labs/containers/docker-practice/README.md) · [Kubernetes](labs/containers/k8s-basic/README.md) · [Helm](labs/containers/helm-practice/README.md) · [Harbor](labs/containers/harbor-practice/README.md) · [Karpenter](labs/containers/karpenter-practice/README.md) · [KEDA](labs/containers/keda-practice/README.md) · [Kyverno](labs/containers/kyverno-practice/README.md) |
| [네트워크와 서버](labs/networking/README.md) | [NGINX](labs/networking/nginx-practice/README.md) · [HAProxy](labs/networking/haproxy-practice/README.md) · [Tomcat](labs/networking/tomcat-practice/README.md) · [Cilium](labs/networking/cilium-practice/README.md) · [Istio](labs/networking/istio-practice/README.md) |
| [데이터와 메시징](labs/data/README.md) | [etcd](labs/data/etcd-practice/README.md) · [Redis](labs/data/redis-practice/README.md) · [Kafka](labs/data/kafka-practice/README.md) · [Elasticsearch](labs/data/elasticsearch-practice/README.md) |
| [모니터링과 관측성](labs/observability/README.md) | [결제 장애 실험](labs/observability/monitoring-test-1/README.md) · [Prometheus](labs/observability/prometheus-practice/README.md) · [Grafana](labs/observability/grafana-practice/README.md) · [Alloy](labs/observability/alloy-practice/README.md) · [OpenTelemetry](labs/observability/opentelemetry-practice/README.md) · [Loki](labs/observability/loki-practice/README.md) · [Mimir](labs/observability/mimir-practice/README.md) · [VictoriaMetrics](labs/observability/victoriametrics-practice/README.md) |

## 실습 전 확인

- **실행 위치**　첫 실험 노트의 Python 명령은 이 저장소 최상단에서 실행합니다. 개별 실습에서 말하는 ‘저장소 루트’는 해당 실습 폴더입니다. 예를 들어 결제 장애를 Docker로 재현할 때는 `labs/observability/monitoring-test-1/`로 이동하세요.
- **설정값**　`REPLACE_ME`, `CHANGE_ME`, 꺾쇠로 감싼 값은 로컬에서 채우세요. 인증 정보와 Terraform 상태 파일은 Git에서 제외하세요.
- **실제 배포**　배포·삭제·원격 설치는 비용이나 서비스 중단을 일으킬 수 있습니다. 별도 실습 환경에서 계정과 대상을 먼저 확인하세요.

---

[런북과 장애 보고서 양식](shared/README.md) · [통합한 저장소와 변경 이력](SOURCES.md) · [외부 자료와 라이선스 고지](THIRD_PARTY_NOTICES.md)
