[AWS 배포 실습](README.md) · [당직자 런북](RUNBOOK.md) · [워크플로 예시](egress.yml.example) · [실행기](deploy.py)

# 플랫폼팀이 한 번 준비하는 배포 환경

GitHub.com의 **별도 비공개 저장소와 단일 AWS 실습 계정**을 가정한다. 실제로 연결해 운영한 기록은 없다. 공개 Lab이나 포크에서는 배포 작업을 열지 않는다. 환경 보호 기능을 쓸 수 없으면 [계정 없는 리허설](README.md)까지만 진행한다. 이 템플릿을 활성화하면 AWS API 호출, 공급자 다운로드, 저장 비용과 실제 자원 변경이 발생할 수 있다.

## 1. 대상과 실행기를 고정한다

- 운영망과 분리한 서울 리전의 기본 VPC가 아닌 빈 전용 VPC를 쓴다. `10.x.0.0/16` 하나, IPv4 전용, 기본 라우팅 테이블의 활성 로컬 경로 하나만 허용한다. 추가 테이블·서브넷·엔드포인트가 없어야 한다. 대상 계정에서 `ap-northeast-2a`, `2c`, 증설 시 `2b` 사용 가능 여부와 할당량을 확인한다. [서브넷의 기본 테이블 상속](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) 때문에 새 연결이 끝나기 전에도 기본 테이블이 중요하다.
- 같은 계정·리전의 비공개 버킷 세 개를 준비한다. 상태, 계획, 서비스 파일 용도를 분리한다. 상태와 계획 버킷은 버전 관리를 켜고 공개 접근 차단, TLS, 암호화와 접근 기록을 설정한다. 계획 버킷의 현재·이전 버전은 감사와 복구 기간에 맞춰 만료시킨다. 상태 버전은 별도의 보존 정책을 쓴다. 템플릿의 상태 설정은 `encrypt = true`다. 고객 관리 KMS 키를 강제한다면 백엔드와 업로드 설정, 두 역할의 키 권한을 따로 설계한 뒤 사용한다.
- 실제 서비스 파일 대신 시험용 버킷과 별도 읽기 역할을 쓴다. [게이트웨이 정책](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)은 그 역할의 `releases/*` 객체 읽기만 허용한다. IAM·버킷 정책, 키 권한과 실제 소비자의 경로를 따로 검증한다.
- GitHub 호스팅 `ubuntu-24.04` x86-64 새 실행기 두 대, Python 3.10 이상, Git, GitHub CLI, AWS CLI v2의 `put-object --if-none-match` 지원 버전을 전제로 한다. Terraform CLI는 [1.15.3](https://releases.hashicorp.com/terraform/1.15.3/), AWS 공급자는 [5.100.0](../examples/private-egress/versions.tf)을 쓴다. 워크플로는 [checkout](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1), [setup-terraform](https://github.com/hashicorp/setup-terraform/commit/dfe3c3f87815947d99a8997f908cb6525fc44e9e), [configure-aws-credentials](https://github.com/aws-actions/configure-aws-credentials/commit/789683517d297d8e6dae7a179e3ab5483a61a739)를 커밋으로 고정한다. 버전을 바꾸면 계획 형식과 정책 검사를 다시 시험한다.

## 2. 배포 권한과 코드 리뷰를 분리한다

1. 비공개 저장소에 `labs/terraform/` 전체를 같은 경로로 가져온다. 워크플로 활성화는 마지막에 한다. `main`은 PR을 통하게 하고 변경 뒤 이전 승인을 무효화한다. 모듈·실행기·테스트·워크플로와 규칙 파일은 별도 소유자가 검토한다. [소유자 예시](../change-management/CODEOWNERS.example)는 실제 팀으로 바꾼 뒤에만 사용한다. 실행기 자체를 바꿀 수 있는 사람에게는 배포 경로를 바꿀 힘도 있다.
2. GitHub Environments에 `egress-plan`, `egress-apply`를 미리 만든다. 두 환경 모두 배포 브랜치는 `main`만, 태그는 제외한다. 적용 환경에는 당직팀 필수 검토, 자체 승인 방지, 관리자 우회 금지를 설정한다. [비공개 저장소의 보호 기능과 요금제](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)를 먼저 확인한다. 검토자 중 한 명이 승인하면 충분하다는 전제다.
3. AWS에 [GitHub OIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)를 구성한다. 역할 이름은 경로 없이 `lab-egress-plan`, `lab-egress-apply`로 고정한다. 각각의 신뢰 정책은 `aud`를 `sts.amazonaws.com`으로, `sub`를 **해당 비공개 저장소와 그 역할 전용 환경**의 실제 발급 형식으로 제한한다. 소유자·저장소 ID가 포함되는 설정도 있다. 조직 전체 와일드카드나 장기 키는 사용하지 않는다. 계획 역할에는 적용 역할 전환 권한이 없다.
4. 당직자는 접근 가능한 전용 팀으로 분리한다. 실행기는 [현재 실행의 환경 검토 기록](https://docs.github.com/en/rest/actions/workflow-runs#get-the-review-history-for-a-workflow-run)에서 승인자 ID와 시작자 ID가 다른지 확인한다. **PR 작성자와 최종 검토자까지 자동 비교하지는 않는다.** 겸직이 가능하다면 별도 조직 규칙이나 보호 검사를 추가해야 한다. 환경·변수·워크플로를 관리하는 권한도 제한한다.

### 역할별 권한 경계

아래는 권한 설계 기준이다. 공급자의 추가 조회와 계정 조직 정책이 달라질 수 있으므로 그대로 붙여 쓰는 IAM 정책으로 취급하지 않는다.

| 대상 | 계획 역할 | 적용 역할 |
| --- | --- | --- |
| 계정·버킷 확인 | [STS 신원](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html), 세 버킷 위치, 상태·계획 버킷 버전 관리 조회 | 동일 |
| 상태 버킷 | 지정 접두사 목록, 상태 키 읽기, 해당 `.tflock`의 읽기·쓰기·삭제 | 같은 권한에 상태 키 쓰기 추가. 상태 본문 삭제 금지 |
| 계획 버킷 | `egress/` 아래 이번 실행의 원본 쓰기. 조건부 생성만 허용 | `s3:GetObjectVersion`으로 지정 버전 읽기. 덮어쓰기·삭제 금지 |
| EC2 | VPC, 서브넷, 테이블과 연결, 엔드포인트 등 공급자 조회 | 조회에 대상 VPC의 서브넷·테이블 생성, 연결, 태그, 게이트웨이 생성·수정 등 필요한 작업만 추가 |
| 서비스 파일·IAM | 객체 읽기와 역할·신뢰 정책 변경 금지 | 동일. 시험 객체 읽기는 별도 소비자 역할 담당 |

[Terraform S3 백엔드](https://developer.hashicorp.com/terraform/language/backend/s3)의 키는 `lab/private-egress/terraform.tfstate`, 작업 공간은 `default`다. `use_lockfile`과 `allowed_account_ids`를 설정한다. 상태용 버킷 정책에서 승인된 주체 외의 쓰기를 차단한다. CLI의 보호 장치로 IAM 통제를 대신할 수 없다.

## 3. 저장소 설정과 입력을 준비한다

다음 여섯 값은 **비공개 저장소의 Actions variables**에 넣는다. 암호나 키를 담지 않는다. 변수의 변경 권한과 변경 기록도 관리한다. 파일을 수정하는 PR 없이 변수를 바꾸면 자동 실행되지 않는다.

| 변수 | 값 |
| --- | --- |
| `LAB_REPOSITORY` | GitHub의 정확한 `소유자/저장소` |
| `LAB_ACCOUNT_ID` | 실습 계정의 12자리 ID |
| `LAB_STATE_BUCKET` | 상태 전용 버킷 이름 |
| `LAB_PLAN_BUCKET` | 버전 관리하는 계획 전용 버킷 이름 |
| `LAB_REVIEWER_IDS` | 허용할 GitHub 사용자 숫자 ID를 공백 없이 쉼표로 연결 |
| `LAB_NETWORK` | 아래 네 필드만 포함한 JSON. 예시 값은 실제 실행에 쓸 수 없다. |

```json
{
  "id": "vpc-00000000000000000",
  "cidr": "10.42.0.0/16",
  "bucket": "example-lab-artifacts",
  "reader_role_arn": "arn:aws:iam::000000000000:role/example-reader"
}
```

[조합 예제](../examples/private-egress/README.md)의 루트에서 플랫폼팀이 신뢰하는 환경으로 [공급자 잠금 파일](https://developer.hashicorp.com/terraform/cli/commands/providers/lock)을 준비한다. 모듈 초기화 후 Linux AMD64 공급자 체크섬과 서명자를 검토해 `labs/terraform/examples/private-egress/.terraform.lock.hcl`을 **비공개 저장소**에 포함한다. 이 준비 단계는 공급자를 다운로드할 수 있다. 공개 예제에는 잠금 파일이 없다. 실행기가 [읽기 전용 초기화](https://developer.hashicorp.com/terraform/cli/commands/init) 중 임의로 선택을 바꾸지 못하도록 했다.

마지막으로 [예시](egress.yml.example)를 비공개 저장소의 `.github/workflows/egress.yml`로 검토·병합한다. 이 파일의 병합 자체가 첫 계획을 시작할 수 있다. 두 영역으로 처음 실행해 검증하고, 동일 입력의 새 실행이 승인 없이 끝나는지 확인한 뒤 [영역 추가](README.md)를 진행한다. 필수 조건이 갖춰지기 전에는 적용을 승인하지 않는다.

## 4. 실행 중 증거와 한계

- [동시 실행 제어](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)는 같은 저장소의 실행을 묶고 진행 중인 작업을 자동 취소하지 않는다. 다른 저장소나 콘솔의 조작은 막지 못한다. 상태 잠금도 사람이 승인하는 동안 유지되지 않는다.
- [저장 계획](https://developer.hashicorp.com/terraform/cli/commands/plan)은 비밀값을 포함할 수 있다. [S3 조건부 쓰기](https://docs.aws.amazon.com/cli/latest/reference/s3api/put-object.html) 후 작업 간에는 버전·해시·대상 지문·생성 시각만 전달한다. [지정 버전](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-object.html)을 내려받아 대조하고 [저장한 원본만 적용](https://developer.hashicorp.com/terraform/cli/commands/apply)한다. 원본과 전체 JSON은 GitHub 산출물이나 PR에 올리지 않는다.
- [자동화 실행 환경](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform)을 맞추기 위해 두 실행기에서 같은 경로에 같은 커밋의 로컬 모듈과 잠금 파일을 복사하고 초기화한다. 경로가 달라지면 중단한다. 임의의 로컬 파일 생성이나 외부 모듈이 필요한 루트로 그대로 확장할 수 없다.
- [계획 JSON](https://developer.hashicorp.com/terraform/internals/json-format)의 자원 변경·변수·출력 차이와 [실제 서브넷](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-subnets.html), [테이블](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-tables.html), [엔드포인트](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-vpc-endpoints.html)를 비교한다. 새 테이블 집합 전체가 미확정인 모양만 허용한다. 공급자 표현이 다르거나 다른 경로가 있으면 중단한다. 최종 조회와 적용 사이의 수동 변경, 일시적 변경 후 원복, 외부 장애까지 감지한다는 보장은 없다.
- [Terraform 적용 이벤트](https://developer.hashicorp.com/terraform/internals/machine-readable-ui) 중 검토된 주소의 완료·실패 응답만 요약한다. 실행기 자체가 끊기면 누락될 수 있다. [런북](RUNBOOK.md)에서 대응 방법을 확인한다.

## 실습 종료와 비용

실행이 끝나도 자원은 남는다. 비용과 보존 기한의 담당자를 시작 전에 정한다. 신규 연결을 막고 소비 중인 워크로드가 없는지 확인한 뒤 별도의 제한된 철거 역할로 해당 상태의 삭제 계획을 검토한다. 대상은 이 실습이 만든 7개 또는 10개 자원이다. 원래 있던 VPC, 버킷, 읽기 역할이 포함되면 중단한다. 연결과 엔드포인트, 테이블, 서브넷의 제거 및 상태 일치를 확인한 뒤 배포 역할 신뢰를 회수하고 계획 버전의 보존 만료를 확인한다. 정규 승인 버튼에는 삭제 권한을 붙이지 않는다.
