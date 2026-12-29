[jaegung94.lab](../../README.md) / [주제별 서가](../../README.md#주제별-서가)

# 프로젝트 탐방

**“정상”이라는 표시 하나로 어디까지 알 수 있을까요?** 네트워크 설계표, API 응답, 블록체인 노드에서 각각 한 가지씩 확인해 봅니다. 세 프로젝트는 독립적으로 열어 볼 수 있고, 아래 질문은 파일만 읽어도 풀 수 있습니다.

## AWS 네트워크와 Private EKS

다섯 서비스가 개발·스테이징·운영 환경을 각각 쓰면 VPC가 15개입니다. 쇼핑몰 운영 환경 한 곳부터 주소를 따라가 보세요.

[프로젝트 안내](cloud-portfolio/README.md) · [구성도](cloud-portfolio/terraform/diagrams/aws-infrastructure-diagram.md) · [포트폴리오 PDF](cloud-portfolio/enterprise-cloud-portfolio.pdf)

<details>
<summary>commerce 운영 VPC에서 첫 번째 Pod 서브넷은 어떻게 정해질까?</summary>

[환경 입력](cloud-portfolio/terraform/services/commerce/prod/main.tf)의 VPC 대역은 `10.65.0.0/16`입니다. [공통 모듈](cloud-portfolio/terraform/modules/service-vpc/main.tf)의 `cidrsubnet(var.vpc_cidr, 3, index)`에 첫 번째 인덱스인 0을 넣으면 `10.65.0.0/19`가 나옵니다. [서브넷 표](cloud-portfolio/docs/service-network-architecture.md#commerce-prod-example)의 첫 칸과 비교해 보세요.

</details>

## Claude와 만든 시세 알림 플랫폼

Go API가 가격을 저장하고 Python 서비스가 사용자가 정한 조건을 검사합니다. 이제 데이터베이스 연결이 끊겼다고 가정해 보세요.

[프로젝트 안내](claude-driven-platform/README.md) · [로컬 실행](claude-driven-platform/README.md#로컬에서-확인하기) · [설계 결정 네 가지](claude-driven-platform/docs/decisions/INDEX.md)

<details>
<summary>데이터베이스에 연결할 수 없어도 API는 200을 반환할까?</summary>

[Go 핸들러](claude-driven-platform/apps/crypto-price-api/internal/handler/handler.go)의 `Health`는 프로세스가 요청을 받으면 200을 반환합니다. `Ready`는 데이터베이스에 `Ping`을 보내고 실패하면 503을 반환합니다. 설정을 읽을 때는 [배포 템플릿](claude-driven-platform/apps/crypto-price-api/helm/templates/deployment.yaml)에서 두 경로가 각각 어떤 검사에 연결되는지 찾아보세요.

</details>

## 블록체인 노드와 입금 감지

노드가 응답하는데 입금 기록이 보이지 않는다면, 노드의 동기화 상태와 입금 수집기가 읽는 데이터를 차례로 확인합니다.

[프로젝트 안내](crypto-domain/README.md) · [노드 모니터링](crypto-domain/docs/monitoring/prometheus-setup.md) · [입금 감지](crypto-domain/docs/exchange-ops/deposit-detection.md)

<details>
<summary>수신 주소만 비교하면 어떤 입금을 놓칠까?</summary>

[예제 수집기](crypto-domain/examples/deposit_monitor.py)는 거래의 `to` 값을 입금 주소 목록과 대조합니다. ERC-20 전송에서 이 값은 토큰 컨트랙트 주소일 수 있습니다. [Transfer 이벤트 구조](crypto-domain/docs/tokens-and-defi/erc20-guide.md)에서 실제 수신 주소가 어디에 기록되는지 살펴보세요.

</details>

---

[첫 실험 노트](../README.md) · [원본과 통합 기준](../../SOURCES.md#프로젝트-자료)
