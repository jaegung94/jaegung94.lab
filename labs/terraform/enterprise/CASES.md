[주문 큐 실습](README.md) · [계정과 모듈 설계](ARCHITECTURE.md) · [변경관리와 복구](OPERATIONS.md)

# AWS를 쓰는 13개 기업은 Terraform을 어떻게 운영했나

**같은 문제라도 조직이 직접 운영하려는 범위에 따라 선택이 달랐다.** Zurich는 새 계정에 공통 설정을 배포하는 일을 AWS Control Tower에 연결했다. Pinterest는 기존 계정 구조의 제약 때문에 자체 파이프라인부터 만들었다. 두 사례를 비교하면 도구를 고르기 전에 조사할 항목이 보인다.

2027년 1월 2일에 6개 대륙의 기업 13곳이 공개한 자료와 AWS·HashiCorp 고객 사례를 검토했다. 각 사례는 게시 당시의 특정 팀이나 시스템에 한정한다. AWS와 다른 클라우드를 함께 쓰는 기업도 포함했다. 회사가 공개한 사실 뒤에 실습을 위한 제안을 **적용 판단**으로 표시했다.

연도는 게시·발표 시점이다. 날짜가 표시되지 않은 고객 사례에는 조사일을 대신 적었다. 지역은 사례를 식별하기 위한 정보이며 AWS 배포 리전을 뜻하지 않는다.

| 먼저 풀 문제 | 비교할 사례 | 내 설계에 남길 결정 |
| --- | --- | --- |
| 계정 발급 | Zurich, Pinterest | AFT를 적용할 전제와 직접 자동화할 부분 |
| 코드 재사용 | LayerX, 우아한형제들, Atlassian | 모듈에 넣을 값, 환경별로 주입할 값, 승격 단위 |
| 배포 심사 | Lyft, DoorDash, OCC | 자동 차단, 담당자 검토, 배포 후 감시의 경계 |
| 팀별 권한 | Indeed, NAB, Cielo, Nedbank | 공통 모듈 유지보수와 서비스 배포의 책임자 |
| 업데이트 추적 | SPH Media | 실제 적용 버전이 오래된 서비스와 담당자 찾기 |

## 1. 계정 발급을 자동화할 때 생기는 차이

### Zurich Insurance Group · 스위스 · 2024년 1월

기존에는 환경 하나를 마련하는 과정에 여러 단계가 필요했다. 개선 후 워크로드 담당자가 Jira Service Management에 요청하면 Azure DevOps가 요청 값을 바탕으로 계정별 Terraform 설정을 생성해 Git에 커밋했다. AWS Control Tower의 Account Factory for Terraform(AFT)이 계정과 기본 설정을 만들고, 후속 리소스는 별도 Terraform Cloud 워크스페이스에서 설정했다.

공통 모듈 하나의 오류가 여러 계정으로 번질 수 있어 하위 환경에서 시험한 뒤 PR 검토와 병합을 거쳤다. 원문에 나오는 **3,000개 이상**은 수용하도록 계획한 계정 규모다. 당시 실제 운영 계정 수를 의미하지 않는다. [AWS Architecture Blog의 Zurich 사례](https://aws.amazon.com/blogs/architecture/how-zurich-insurance-group-built-their-scalable-account-vending-process-using-aws-account-factory-for-terraform/)

### Pinterest · 미국 · 2026년 6월

대규모 Spark 작업을 기존 계정에 넣으면 EC2 API 호출량, 네트워크 사용량, 사설 IP 여유가 다른 서비스의 가용성에 영향을 줄 수 있었다. 이 결과가 계정을 분리할 근거가 됐다.

당시 조직과 계정 구성으로는 Control Tower와 AFT를 바로 도입하기 어려웠다. 공통 설정 목록을 정하고 리소스별 Terraform 모듈과 PR 자동 생성 파이프라인을 먼저 만들었다. 일부 항목은 수작업으로 남았지만 초기 계정 준비 기간은 약 한 달에서 2주로 줄었다. 이후 계정 유형별 하위 모듈과 공유 네트워크 운영도 발전시켰다. [Pinterest 엔지니어와 AWS의 전환 기록](https://aws.amazon.com/blogs/mt/from-monolith-to-multi-account-pinterests-aws-organization-transformation-journey/)

**적용 판단** · 먼저 관리 계정에 업무 시스템이 있는지, 필수 보안 설정과 계정 유형이 정의됐는지, 기존 네트워크를 누가 소유하는지 조사한다. Control Tower를 쓰고 있다면 AFT 요청 방식부터 검토한다. 기존 환경과 맞지 않으면 반복 가능한 최소 설정과 승인 절차를 먼저 코드화한다. [AWS가 정한 AFT의 적용 범위](https://docs.aws.amazon.com/controltower/latest/userguide/aft-overview.html)

## 2. 공통 모듈과 환경별 배포를 분리하는 방법

### LayerX · 일본 · 2025년 3월

바쿠라쿠 사업부는 제품별 저장소가 늘면서 유지보수 비용이 커지자 인프라를 하나의 저장소로 모았다. 최상위에서 재사용 모듈, 공통 기반, 기존 저장소에서 이전한 구성, 서비스 구성을 분리했다. 서비스 아래에서는 공급자와 프로젝트, 환경을 나눴다. 아래는 공개한 구조에서 AWS 부분을 추린 것으로 서비스명은 단순화했다. [LayerX 엔지니어의 모노레포 해설](https://tech.layerx.co.jp/entry/2025/03/24/113651)

```text
terraform/
├── modules/aws/                 공통 모듈
├── platform/aws/                기반 리소스
├── repos/aws/                   기존 저장소에서 옮긴 구성
└── services/aws/<서비스>/
    ├── base/                    환경이 공유하는 구현
    ├── dev/                     개발 환경
    ├── stg/                     검증 환경
    └── prd/                     운영 환경
```

AWS CodeBuild가 PR에서 계획을 만들고 병합 후 개발 환경에 적용했다. 검증·운영에서는 `base`를 가리키는 커밋 해시를 바꾸는 PR을 자동으로 만들었다. 저자는 당시 공통 모듈의 모든 사용처를 찾아 계획하는 문제와 계획·적용 역할이 달라 저장한 계획을 활용하기 어려웠던 점도 밝혔다. 이 두 제약은 설계 검토 때 그대로 확인할 가치가 있다. [같은 글의 배포 흐름과 과제](https://tech.layerx.co.jp/entry/2025/03/24/113651)

### 우아한형제들 · 한국 · 2019년 9월

신사업 부문의 한 팀은 SQS와 CloudWatch처럼 함께 필요한 리소스를 한 디렉터리에 두고, 환경별로 변수를 바꿔 호출했다. 큐 정책이 큐 ARN을 참조하고 큐도 정책을 참조하는 순환 의존성은 정책을 별도 리소스로 분리해 해결했다. 콘솔이 자동 생성하던 정책을 이전 과정에서 놓칠 수 있다는 점도 기록했다. [우아한형제들 기술 블로그의 도입 회고](https://techblog.woowahan.com/2646/)

이 사례는 모듈 경계와 의존성 문제를 이해하는 데 유용하다. 오래된 예제의 문법과 상태 공유 방법은 [현재의 모듈·상태 설계](ARCHITECTURE.md)와 구분해 읽는다.

### Atlassian · 호주 · 2025년 12월

고객 데이터 레이크의 Kinesis, S3, Spark·Databricks 작업 등을 Terraform으로 정의했다. 새 리전을 추가할 때 리전과 네트워크 설정을 매개변수로 넘겨 같은 구성을 재사용했다. 고객 데이터의 지역 간 이전은 별도 처리 과정으로 다뤘다. [Atlassian의 다중 리전 데이터 레이크 구축기](https://www.atlassian.com/blog/how-we-build/building-a-multi-region-compliant-customer-data-lake-at-scale)

**적용 판단** · LayerX의 버전 승격, 우아한형제들의 리소스 묶음, Atlassian의 리전 입력을 조합할 수 있다. 예를 들어 `orders-queue` 모듈을 한 번 출시하고 서울 개발 → 서울 운영 → 타 리전 운영 순으로 각 루트의 버전을 변경한다. 기존 데이터 복제와 전환은 따로 검증한다.

## 3. 변경 검토를 어디까지 자동화할까

### Lyft · 미국 · 2021년 3월

발표 당시 2,000개가 넘는 Terraform 프로젝트를 Atlantis로 관리했다. S3 백엔드 구성을 중앙에서 표준화하고 상태 접근을 제한했다. 다른 엔지니어의 승인과 상태 검사 통과를 요구했으며, Conftest와 Open Policy Agent(OPA)로 주요 자원의 삭제와 교체과 허용되지 않은 모듈 사용을 검사했다.

장애나 변경 동결 기간에는 전체 적용을 중단할 수 있게 했다. 실행 성공률·지연과 함께 저장소, PR, 프로젝트 단위로 변경을 찾을 수 있는 로그를 남겼다. **프로젝트 수와 AWS 계정 수는 다른 지표다.** [Lyft Engineering의 Atlantis 운영기](https://eng.lyft.com/running-atlantis-at-lyft-b95c7fa51db1)

### DoorDash · 미국 · 2022년 9월, 2023년 12월

GitHub PR이 열리면 Atlantis가 계획을 만들고 Conftest가 S3에서 가져온 Rego 정책으로 평가해 결과를 댓글로 남겼다. 승인된 모듈을 정해진 방식으로 사용한 변경과 보안·네트워크 전문가 검토가 필요한 변경을 구분했다. [DoorDash의 정책 자동화 사례](https://careersatdoordash.com/blog/how-doordash-ensures-velocity-and-reliability-through-policy-automation/)

후속 글에서는 계정별로 Atlantis를 분리해도 계획 단계에서 실행되는 코드를 신뢰할 수 있는지 검토해야 한다고 설명했다. 계정마다 독립된 실행기를 두면 설정 변경에 필요한 PR도 많아지는 운영 비용을 짚었다. [DoorDash의 실행 환경과 리뷰 부담 분석](https://careersatdoordash.com/blog/atlantis-hardening-and-review-fatigue/)

### Options Clearing Corporation (OCC) · 미국 · 2026년 4월

Control Tower와 AFT로 계정 기본 구성을 표준화했다. Terraform 파이프라인의 Sentinel이 배포 전 정책 위반을 확인하고, AWS Organizations의 서비스 제어 정책(SCP)이 허용 권한의 상한을 제한하며, AWS Config가 운영 중 구성 이탈을 탐지했다. 복구 검증도 정기적인 운영 활동으로 다뤘다. [AWS 금융 산업 블로그의 OCC 사례](https://aws.amazon.com/blogs/industries/how-occ-built-a-governed-cloud-foundation-and-then-stress-tested-it/)

**적용 판단** · 세 사례를 함께 보면 검토 대상을 선별하는 규칙, 계정 권한의 한도, 배포 이후의 탐지와 중단 기능이 각각 필요하다. 예를 들어 SQS 보관 기간 단축은 계획의 값 비교로 잡고, 운영 계정에서 누가 변경할 수 있는지는 IAM으로 제한하고, 실제 변경 후 적체량은 CloudWatch로 확인한다.

## 4. 서비스 팀이 직접 배포하도록 권한을 나누는 방법

### Indeed · 미국 · 2022년 12월

AWS 이전 과정에서 Terraform Enterprise(TFE) 공급자와 YAML로 엔지니어가 워크스페이스를 만들고 팀을 배정하는 절차를 구현했다. 요청과 변경의 흔적은 Git에 남겼다. 워크스페이스를 나눌 때는 전체 리소스가 사라졌을 때의 영향과 분리 후 관리 부담을 함께 평가하라고 제안했다. 공통 모듈에 이름 검증과 모니터링을 추가하고 채택 버전을 추적하는 방법도 소개했다. [Indeed 실무자의 HashiConf 발표](https://www.hashicorp.com/en/resources/how-indeed-used-terraform-in-its-move-to-aws)

### National Australia Bank (NAB) · 호주 · 2020년 12월

AWS와 Azure를 사용하는 조직에서 TFE 기반 공통 모듈, 컨테이너·서버리스 배포 패턴, 보안과 준수 검사가 들어간 Jenkins 파이프라인을 함께 제공했다. 여러 팀이 공통 모듈 개발과 업데이트에 기여하고 각 팀이 파이프라인에서 새 버전을 도입했다. [NAB 엔지니어의 HashiConf 발표](https://www.hashicorp.com/en/resources/building-nab-engineering-foundations-with-terraform-enterprise)

### Cielo · 브라질 · 게시일 미표기

AWS·Azure와 자체 인프라를 다룬 고객 사례다. 플랫폼 팀이 재사용 모듈을 만들고 개발 조직이 필요한 구성을 조합했으며, Sentinel 정책으로 배포 기준을 검사했다. 전자지갑 CieloPay 프로젝트에서 여러 팀이 같은 방식으로 각자의 기반 환경을 준비했다. [HashiCorp 고객 사례, 2027년 1월 2일 확인](https://www.hashicorp.com/en/case-studies/cielo)

### Nedbank · 남아프리카공화국 · 게시일 미표기

AWS와 Azure를 포함한 환경에서 앱 팀이 지정 모듈을 사용하고 상태를 올바르게 보관하도록 하는 일이 과제였다. 분야별 전문가가 모듈을 제공하고 개발자는 화면에서 필요한 자원을 요청했다. HCP Terraform 실행 과정에서 기준을 적용하고 감사 이력을 남겼다. [HashiCorp 고객 사례, 2027년 1월 2일 확인](https://www.hashicorp.com/en/case-studies/nedbank)

**적용 판단** · 개발자가 직접 HCL을 다룰 수 있다면 모듈과 PR 예제만으로 시작할 수 있다. 같은 요청을 지원팀이 반복해서 대신 작성한다면 화면이나 YAML로 입력을 받아도 된다. 어느 경로를 쓰든 실제 요청자·모듈 버전·대상 계정·승인 결과를 한 실행 기록으로 추적할 수 있어야 한다.

## 5. 배포한 뒤 오래된 모듈을 어떻게 찾아낼까

### SPH Media · 싱가포르 · 2025년 10월

HCP Terraform에서 AFT 검증·운영용 조직과 애플리케이션용 조직을 분리했다. Explorer 데이터를 S3에 모으고 Glue로 목록을 만들어 Athena로 조회한 뒤 QuickSight에서 시각화했다. 모듈과 공급자 사용 버전, 비활성 워크스페이스를 찾아 담당 팀에 업데이트를 요청하는 데 활용했다. [SPH Media 실무자가 HashiCorp에 기고한 운영 대시보드 사례](https://www.hashicorp.com/en/blog/sph-media-shares-its-custom-hcp-terraform-operational-dashboard)

**적용 판단** · 첫 단계는 대시보드보다 사용처 목록을 채우는 일이다. 예를 들어 공통 큐 모듈의 지원이 종료될 때 어느 운영 서비스가 영향을 받는지, 누구에게 연락할지 다음과 같이 찾을 수 있어야 한다.

| 루트 예시 | 실행 계정 | 모듈과 적용 버전 | 목표 버전 | 담당자와 다음 행동 |
|---|---|---|---|---|
| `dev/…/orders-queue` | orders-dev | queue 1.5.0 | 1.5.0 | 주문 팀이 검증 결과 첨부 |
| `prod/…/orders-queue` | orders-prod | queue 1.4.2 | 1.5.0 | 주문 팀이 운영 승격 PR 작성 |
| `prod/…/billing-queue` | billing-prod | queue 1.4.2 | 1.5.0 | 결제 팀이 호환성 검토 |

이 표의 값은 가상이다. Git에 선언된 버전과 **마지막으로 적용에 성공한 버전**을 따로 보관해야 병합 후 실패한 환경을 놓치지 않는다.

## 서로 다른 사례를 비교할 때

- **리소스 단위 모듈과 서비스 단위 모듈**을 모두 볼 수 있다. 접근 정책·암호화·로그처럼 조직 표준을 한 곳에서 강제할 일이 많으면 작은 모듈도 의미가 있다. 모듈이 입력을 그대로 전달하기만 한다면 여러 리소스를 함께 다루는 서비스 경계가 더 단순하다. [AWS의 모듈 구성 지침](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html)
- **도입 성과의 단위**를 구분한다. 계정 발급 시간, 애플리케이션 배포 소요 시간, 관리 프로젝트 수는 직접 비교할 수 없다. 우리 조직에서는 같은 유형의 변경 전후를 측정한다.
- **공개된 범위**를 지킨다. 회사가 특정 도구를 썼다는 사실만으로 실제 폴더명, 승인 인원, 비용, 백엔드 권한을 추정하지 않았다. [계정과 모듈 설계](ARCHITECTURE.md)는 가상 주문 서비스에 맞춘 제안이다.

**직접 결정하기** · [주문 큐 변경 요청](README.md)을 읽고 DoorDash의 정책 검사로 찾을 수 있는 사실 한 가지와, 주문 팀이 별도로 확인해야 할 사실 한 가지를 [검토 기록](CHANGE.md)에 적어 본다.
