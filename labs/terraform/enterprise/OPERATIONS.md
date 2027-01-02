[주문 큐 실습](README.md) · [모듈 설계](ARCHITECTURE.md) · [승인과 실행 주체](../../../02-devops-sre-platform/03-infrastructure-as-code/CHANGE-MANAGEMENT.md)

# 변경 요청부터 장애 복구까지 무엇을 확인할까

**코드 승인과 실행 승인을 구분한다.** 코드 리뷰에서는 의도와 구현을 본다. 운영 실행을 승인할 때는 실제 대상 계정의 상태에서 나온 최종 계획과 복구 가능성을 본다. 아래는 병합 후 최종 계획을 만드는 CLI 기반 팀을 위한 절차다. 조직의 통제 요건에 따라 승인자와 예외 범위를 정한다.

## 1. 변경의 위험도와 승인자를 정한다

| 변경 유형 | 예시 | 제안하는 승인과 증거 |
|---|---|---|
| 문서·서식 | 설명 또는 오탈자 수정 | 실행 파일·정책·배포 입력에 영향이 없는지 자동 확인하고 동료가 검토한다. |
| 표준 변경 | 검증된 범위 내의 일반 경보 임계값 조정 | 서비스 소유자가 경보 기준, 영향 서비스, 되돌릴 값과 계획을 확인한다. |
| 공유 기반 | 여러 팀이 사용하는 네트워크·DNS·공통 모듈 배포 | 플랫폼 담당자와 영향받는 서비스 담당자가 사용처, 단계별 배포 범위, 중단 조건을 확인한다. |
| 권한·보안 | IAM 신뢰 범위 확대, 외부 공개, 감사 설정 변경 | 보안 담당자가 접근 주체, 리소스, 허용 동작, 예외 만료일을 확인한다. 조직의 금지 항목이면 차단한다. |
| 데이터·상태 | 큐 보관 기간 단축, DB 교체, 다른 상태로 이전 | 데이터 소유자와 운영 담당자가 손실 가능성, 복구 시험, 이전 순서를 확인한다. 미확인 손실 위험이 있으면 보류한다. |
| 긴급 변경 | 장애 확산을 막기 위한 최소한의 임시 조치 | 사고 지휘자가 범위와 기한을 지정한다. 실행자·시각·결과를 남기고 사후 PR과 재검증 담당자를 지정한다. |

한 PR이 여러 유형에 걸치면 모두 적용한다. 운영 승인은 작성자와 분리한다. 공통 모듈 출시를 승인해도 운영 계정에서의 리소스 교체까지 자동 승인되는 것은 아니다.

**GitHub 예시** · `CODEOWNERS`로 검토 요청을 보낼 수 있다. 소유자 검토를 필수로 설정해도 같은 패턴에 여러 팀을 나열하면 그중 한 팀의 승인으로 조건을 충족할 수 있다. 보안 팀과 서비스 팀 양쪽 승인이 필요하다면 별도 필수 검사나 배포 승인 절차로 강제한다. [GitHub의 코드 소유자 동작](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)

## 2. 하나의 운영 변경을 끝까지 추적한다

```text
PR 단계     요청 작성 → 영향 범위 확인 → 격리 검사 → PR 계획 검토
병합 후     최종 계획 생성 → 정책 재검사 → 운영 실행 승인
실행 단계   승인 조건 재확인 → 승인된 계획 적용 → 서비스 검증 → 기록
```

| 단계 | 담당과 산출물 | 중단 조건 |
|---|---|---|
| ① 요청 | 작성자가 목적, 루트, 계정, 리전, 데이터 영향, 비용 변화, 복구 담당자를 기록한다. | 소유자 또는 대상 환경을 확인할 수 없다. |
| ② 범위 계산 | CI가 모듈 호출 관계, 공통 설정, 정책 변경에서 영향받는 루트를 구한다. | 누락된 계획이 있거나 변경 경로와 소유 팀을 연결할 수 없다. |
| ③ 검증 | 격리된 환경에서 포맷, 초기화, 문법·공급자 스키마 검사, 모의 테스트를 수행한다. | 잠금 파일이 예상 없이 바뀌거나 검증이 실패한다. |
| ④ PR 검토 | 신뢰할 수 있는 코드만 대상별 읽기 역할로 계획한다. 정책 결과, 삭제·교체 사유, 서비스 영향과 비용을 검토한다. | 예상 밖 권한 확대, 데이터 손실, 설명되지 않은 변경이 있다. |
| ⑤ 최종 계획 | 병합된 커밋으로 배포 대상 루트를 새로 계획한다. 커밋·루트·계정·상태 키·도구 버전·계획 식별값을 한 실행에 묶고 정책을 다시 검사한다. | PR에서 본 결과와 중요한 차이가 있으면 검토 단계로 되돌린다. |
| ⑥ 승인과 실행 | 승인자가 최종 계획과 증거를 보고 승인한다. 배포 작업이 실행 대상과 계획 무결성을 확인하고 해당 계획만 적용한다. | 다른 변경이 먼저 적용됐거나 변경 동결, 계획 만료, 드리프트, 대상 불일치가 확인됐다. |
| ⑦ 검증과 종료 | 담당자가 실제 속성, 시험 요청, 오류율, 지연, 적체와 후속 계획을 확인하고 변경 기록에 연결한다. | 이상이 있으면 다음 환경으로의 확대를 멈추고 복구 절차를 시작한다. |

개발과 운영은 별도 실행이다. **환경 사이에서는 검증한 코드 버전을 전달한다. 각 환경 안에서는 승인한 계획을 그대로 적용한다.** 개발 계획 파일을 운영에서 재사용하지 않는다. [HashiCorp의 자동화 워크플로](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform) · [저장한 계획의 적용 동작](https://developer.hashicorp.com/terraform/cli/commands/apply)

<details>
<summary>운영 환경의 CLI 단계와 승인 경계 보기</summary>

준비된 루트에서 실행할 단계별 예시다. 검증 작업과 최종 계획 작업은 별도 디렉터리에서 시작한다. [주문 큐 실습](README.md)은 자격 증명 없이 입력 규칙과 모의 계획만 검사한다. 아래 명령은 실제 운영 과정을 설명하는 예시로, 실습에서는 실행하지 않는다.

**검증 작업** · 잠금 파일이 있는 루트에서 백엔드에 연결하지 않고 검사한다. 공급자와 모듈을 내려받을 수 있으므로 사용할 출처와 실행 환경도 관리한다.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
```

루트 밖의 공통 모듈에는 별도 검사를 실행한다. `terraform test`는 기본적으로 실제 리소스를 생성할 수 있다. 일반 PR은 검토된 `mock_provider`와 `command = plan` 테스트로 제한하고, 실환경 통합 테스트는 격리된 계정에서 비용 한도와 정리 절차를 갖춰 수행한다. [Terraform 테스트 동작](https://developer.hashicorp.com/terraform/language/tests) · [모의 공급자](https://developer.hashicorp.com/terraform/language/tests/mocking)

**최종 계획 작업** · 보호된 러너가 대상 역할과 백엔드를 확인한 뒤 실행한다. 아래 결과는 제한된 리뷰 화면에서 확인한다.

```sh
terraform init -input=false -lockfile=readonly
terraform plan -input=false -lock-timeout=5m -out=review.tfplan
terraform show -no-color review.tfplan
```

**승인 이후의 배포 작업** · 저장한 계획을 인수로 주면 추가 확인 없이 실행된다. CI에서 승인 여부를 먼저 검사해야 한다.

```sh
terraform apply -input=false -lock-timeout=5m review.tfplan
```

최종 계획별로 승인 시각, 실행 ID와 파일 해시를 기록한다. 해시는 보호된 승인 기록과 대조한다. 계획 파일과 해시를 함께 바꿀 수 있는 공간에만 보관하면 검증이 무의미하다. 작업이 분리되어도 CLI·공급자 버전, OS·CPU, 작업 경로와 필요한 파일을 일치시킨다. 대상 역할이 다르면 동일한 계정·리전·리소스를 바라보는지 재확인한다. [Terraform 자동화 환경 제약](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform)

</details>

### 실행기와 민감 정보 보호

- 외부 기여나 신뢰하지 않은 PR에는 운영 역할, 상태, 내부 비밀을 제공하지 않는다. 권한이 있는 워크플로에서 검토 전 PR 코드를 체크아웃해 실행하지 않는다. [GitHub Actions의 안전한 사용](https://docs.github.com/en/actions/reference/security/secure-use)
- GitHub Actions라면 OIDC로 단기 AWS 역할을 받는다. IAM 신뢰 정책에서 `aud`와 `sub`를 확인하고 실제 저장소의 식별자 형식과 환경을 좁혀 지정한다. 운영 환경에는 허용 브랜치와 배포 승인 규칙을 둔다. [GitHub의 AWS 연동 지침](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
- 워크로드의 조회 역할과 변경 역할, 백엔드 상태 접근 권한을 구분한다. 상태별 CI 대기열은 승인 대기와 실행 순서를 조정하고, 백엔드 잠금은 동시 쓰기를 막는다. 계획 이후 실제 AWS 설정이 달라졌다면 상태 잠금만으로 알아낼 수 없으므로 새로 계획한다.
- 상태, 저장된 계획과 `terraform show -json` 결과는 비밀을 포함할 수 있다. `sensitive = true`는 출력 가림 기능이다. 일반 PR에는 필요한 변경 요약만 게시하고 원본은 암호화, 접근 제한, 만료 정책을 적용한다. [민감 정보 처리](https://developer.hashicorp.com/terraform/language/manage-sensitive-data) · [JSON 출력 주의점](https://developer.hashicorp.com/terraform/cli/commands/show)

## 3. 계획 검사에서 놓치기 쉬운 변경

정책 엔진은 보호된 실행기 안에서 계획 JSON의 `resource_changes`를 검사한다. 검토자는 리소스 주소, 동작, 변경 전후 값, 산정이 끝나지 않은 값과 교체 이유를 함께 본다. [Terraform 계획 JSON 형식](https://developer.hashicorp.com/terraform/internals/json-format)

| 검사할 신호 | 이유와 대응 |
|---|---|
| `change.actions`에 `delete` 포함 | 삭제 또는 교체다. `["create","delete"]`와 `["delete","create"]`를 모두 잡고 `replace_paths`와 실제 중단 가능성을 확인한다. |
| `update`이지만 보관 기간 감소, 백업 해제, 접근 대상 확대 | 리소스 개수보다 속성의 의미가 중요하다. 손실·누출 가능성을 평가한 뒤 전문 검토로 보낸다. |
| 보안·데이터 관련 값이 `after_unknown`에 있음 | 계획에서 확정할 수 없는 값을 안전하다고 간주하지 않는다. 입력을 명시하거나 선행 변경 뒤 다시 계획한다. |
| 관리 대상에서 제외, 다른 주소로 이동, 기존 자원 편입 | 실제 객체 ID와 양쪽 소유자를 매핑한다. 리소스 생성·삭제가 0이어도 상태 소유권은 바뀔 수 있다. |
| 검사 실패, 해석하지 못한 형식, 일부 계획 누락 | 정책 통과로 처리하지 않는다. 절차를 중단하고 검사기를 복구하거나 별도 변경으로 분리한다. |

예외가 필요하면 **규칙 ID, 대상 주소, 사유, 보완 조치, 승인자, 만료 시각**을 기록한다. 특정 서비스의 예외가 전체 조직에 적용되지 않도록 범위를 제한한다. 정책 자체에도 허용·차단·값 미확정·예외 만료 테스트를 둔다.

## 4. 조직에 맞는 실행 방식 선택

| 방식 | 어떤 팀에 적합한가 | 운영자가 맡을 일 |
|---|---|---|
| Terraform CLI와 기존 CI | 이미 승인·배포 체계가 있고 직접 구성할 팀이 있다. | 백엔드, 역할, 계획 보호, 실행 대기열, 감사 이력을 직접 연결한다. [자동화 지침](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform) |
| Atlantis | PR에서 계획을 보고 명령으로 적용하는 방식이 필요하다. | 승인·병합 가능 여부·기준 브랜치 동기화 조건을 설정하고 서버 권한과 저장소별 허용 범위를 관리한다. [명령 실행 조건](https://www.runatlantis.io/docs/command-requirements) |
| HCP Terraform 또는 TFE | 팀별 워크스페이스와 공통 실행·정책·모듈 배포를 중앙에서 관리하려 한다. | 권한, 구독·설치 형태, 실행 네트워크, 정책 지원 범위를 확인한다. HCP의 VCS 흐름은 PR 계획과 병합 후 실행을 구분한다. [HCP 실행 흐름](https://developer.hashicorp.com/terraform/cloud-docs/workspaces/run/ui) · [정책 적용](https://developer.hashicorp.com/terraform/cloud-docs/policy-enforcement) |
| Terragrunt 병행 | 계정과 리전별 반복 설정이나 루트 사이의 실행 순서가 복잡해졌다. | 의존 관계와 실행 순서를 관리한다. 승인과 자격 증명 통제는 선택한 CI에서 별도로 구성한다. [실행 대기열](https://docs.terragrunt.com/features/stacks/run-queue/) |

같은 상태에 대해 두 시스템이 각각 변경을 실행하지 않도록 적용 경로를 하나로 정한다. 예를 들어 Atlantis가 PR 단계에서 이미 적용했다면 병합 후 별도 CI가 다시 적용하는 구조를 피한다.

## 5. 장애와 예외 상황에서의 행동 순서

### 일부만 적용된 뒤 실패했다

1. 같은 상태에 대한 후속 실행과 의존 서비스 배포를 멈춘다. 실패한 실행 ID, 커밋, 오류 메시지와 완료된 리소스 목록을 보존한다.
2. 실제 AWS 리소스, 최신 상태, 의도한 설정을 비교한다. Terraform은 부분 성공을 자동으로 되돌리지 않는다. 원격 상태 기록까지 실패했다면 실행기에 남은 복구용 상태를 접근 제한된 곳에 보존하고 상태 복구부터 진행한다.
3. 원인을 수정하고 **새 계획**을 검토한다. 생성이 끝났지만 상태에 없는 객체는 ID와 소유권을 확인해 편입 여부를 결정한다. 저장해 둔 이전 계획을 그대로 재실행하지 않는다.
4. 복구 후 시험 요청과 실제 서비스 지표를 확인한다. 데이터 복원은 서비스의 백업·재처리 절차에 따른다. 코드 되돌리기나 상태 복원만으로 지워진 데이터가 복원되지는 않는다.

[HashiCorp의 부분 실패 처리](https://developer.hashicorp.com/terraform/tutorials/cli/apply) · [상태 백업 복구](https://developer.hashicorp.com/terraform/cli/state/recover)

### 상태가 잠겼거나 손상됐다

- **잠금 충돌**은 잠금 ID, 보유자, 실행 로그, 진행 중인 작업부터 대조한다. 자신의 실패한 작업이 남긴 잠금임이 확인된 경우에만 담당자가 해당 ID로 강제 해제를 검토한다. `-lock=false`로 경쟁 실행을 허용하지 않는다. [잠금 해제 시 주의사항](https://developer.hashicorp.com/terraform/language/state/locking)
- **상태 손상**은 모든 쓰기를 동결하고 현재 버전과 정상 후보를 따로 보존한다. 상태 계보와 일련번호, 객체 ID, 마지막 정상 실행을 대조한다. 복구 담당자가 승인된 절차로 복구한 뒤 실제 AWS와 일반 계획을 비교해 예기치 않은 재생성이 없는지 확인한다. 이전 S3 버전으로 덮어쓰는 일을 일반 롤백으로 사용하지 않는다.

### 콘솔에서 긴급 변경이 발생했다

장애 중에는 대상과 유효 시간이 제한된 비상 역할을 사용한다. 사고 번호, 사유, 변경 전후 값과 CloudTrail 기록을 연결하고 권한을 회수한다. 이어서 `terraform plan -refresh-only`로 실제 설정과 상태의 차이를 관찰하고 일반 `plan`으로 현재 코드가 무엇을 되돌리려는지 확인한다.

- **유지할 조치**라면 설정을 코드로 반영하고 검토한 뒤 재계획한다.
- **임시 조치**라면 서비스 복구 후 원래 값으로 돌아가는 계획을 검토한다.
- **출처가 불명확한 조치**라면 자동 덮어쓰기를 중지하고 보안 담당자가 원인을 확인한다.

`refresh-only`를 적용하면 관찰한 변경이 상태에 기록된다. HCL은 그대로이므로 다음 일반 계획까지 확인해야 한다. 주기적인 `terraform plan -detailed-exitcode`는 `0`이 차이 없음, `1`이 실행 오류, `2`가 변경 있음이다. `2`에는 아직 배포하지 않은 코드 변경도 포함될 수 있다. 실제 적용 커밋과 입력을 기준으로 원인을 분류한다. [드리프트 조사](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift) · [계획 종료 코드](https://developer.hashicorp.com/terraform/cli/commands/plan)

### 리소스 주소나 상태 소유자를 바꾼다

| 목적 | 안전하게 확인할 순서 |
|---|---|
| 같은 상태 안에서 주소 변경 | `moved` 블록으로 구·신 주소를 연결한다. 주소만 바뀌고 실제 변경이 없는지 확인한다. 이전 버전을 쓰는 호출자가 남아 있다면 이동 이력을 유지한다. [모듈 리팩터링](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) |
| 이미 운영 중인 AWS 자원 편입 | 다른 상태의 소유 여부와 실제 ID를 확인한다. 리소스 정의와 `import` 블록을 작성하고, 편입과 예상 밖 변경을 분리한다. [기존 리소스 가져오기](https://developer.hashicorp.com/terraform/language/import) |
| 두 상태 사이의 소유권 이전 | Terraform 1.7 이상에서 양쪽 실행을 동결하고 백업한다. 새 정의와 가져올 ID를 미리 검증한다. 원본의 `removed`에 `destroy = false`를 명시해 관리만 해제한 뒤 목적지에서 `import`한다. 양쪽의 일반 계획과 단일 소유를 확인하고 자동화를 재개한다. [상태 간 이전 지침](https://developer.hashicorp.com/terraform/language/state/refactor) |

이전 도중 목적지 편입이 실패하면 자동화를 계속 동결한다. 실제 자원을 다시 생성하지 않도록 목적지 상태와 AWS ID부터 대조한다. 필요하면 목적지에 연결되지 않았음을 확인한 후 원본에 다시 편입한다. 실제 객체 한 개가 두 상태에 동시에 연결되지 않도록 한다. [Terraform 상태의 일대일 대응](https://developer.hashicorp.com/terraform/language/state)

## 6. 운영이 개선되는지 확인한다

| 측정값 | 계산 방법 | 다음 조치 |
|---|---|---|
| 계획 누락 수 | 예상 영향 루트 중 성공한 계획이 없는 수 | 누락된 의존 관계나 경로 필터 수정 |
| 운영 변경 대기 시간 | 최종 계획 생성부터 승인까지의 중앙값과 상위 95% 지점 | 오래 걸리는 위험 유형과 승인자 병목 확인 |
| 변경 실패율 | 장애·복구가 필요했던 운영 변경 수 ÷ 전체 운영 변경 수 | 반복되는 장애를 정책 또는 모듈 테스트로 추가 |
| 미해결 드리프트 | 최초 발견 후 미해결 건수와 경과 시간 | 원인과 담당자를 지정하고 기한을 넘긴 건 검토 |
| 구버전 사용률 | 지원 종료 버전이 배포된 루트 수 ÷ 해당 모듈을 쓰는 전체 루트 수 | 소유 팀별 업그레이드 PR과 이전 지원 제공 |

처음에는 운영 계정 한 곳에서 계획 누락, 승인 대기, 실패 복구 사례를 기록한다. 실제 지연의 원인을 파악한 뒤 반복되는 저위험 변경만 자동화 범위에 추가한다.

[주문 큐 변경 기록](CHANGE.md) · [서브넷 변경 심사](../change-management/README.md) · [승인 뒤 계획이 달라지는 배포 리허설](../delivery/README.md)
