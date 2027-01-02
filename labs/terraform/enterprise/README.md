[실습실](../../README.md) · [Terraform 실습](../README.md) · [기업 사례 13편](CASES.md) · [검토 기록](CHANGE.md)

# AWS에서 Terraform을 운영하는 법과 주문 큐 변경 심사

주문이 접수된 지 24시간이 지나면 자동으로 처리하지 않기로 했다. 서비스팀이 Amazon SQS에서 메시지를 보관하는 기간을 4일에서 1일로 줄이는 변경을 요청했다. 입력 시험은 모두 통과했고 Terraform 계획은 **수정 1건, 삭제 0건**이다. 오늘 정오에 적용해도 될까?

운영 당직자를 맡아 [검토 기록](CHANGE.md)에 결정을 남긴다. 이 사건의 계정, 주문과 계획은 모두 가상이다. GitHub에서 자료를 읽는 것만으로 끝까지 풀 수 있다. 선택 실습은 로컬 파일로 실행하며 AWS 계정, 공급자 다운로드, 배포 권한이 필요 없다.

## 먼저 읽을 자료 고르기

| 알고 싶은 내용 | 읽을 자료 | 이번 변경에 적용할 질문 |
| --- | --- | --- |
| 대규모 조직이 계정과 권한을 나누는 방법 | [13개 기업의 공개 사례와 원문](CASES.md) | 플랫폼팀이 공통으로 검사할 일과 주문팀이 판단할 일은 무엇인가? |
| 모듈·루트·상태 파일을 나누는 기준 | [AWS 계정과 Terraform 모듈 구조](ARCHITECTURE.md) | 운영 입력 한 줄과 여러 서비스가 공유하는 모듈의 기본값 변경은 어디까지 전파되는가? |
| PR부터 운영 승인, 실패 후 복구까지 | [변경관리와 장애 대응](OPERATIONS.md) | 무엇을 확인하기 전까지 운영 반영을 보류할 것인가? |

<details>
<summary>처음 접하는 용어 정리</summary>

- **루트 모듈**은 Terraform을 실행하는 디렉터리다. 여기서 재사용하는 **자식 모듈**이 큐와 실패 처리 정책을 정의한다.
- **상태**는 코드의 주소와 AWS 리소스를 연결한다. 메시지 본문은 저장하지 않는다. [Terraform의 상태 관리](https://developer.hashicorp.com/terraform/language/state)
- **계획**은 Terraform이 바꾸려는 리소스와 속성을 보여 준다. [계획의 동작](https://developer.hashicorp.com/terraform/cli/commands/plan)
- **원본 큐**는 작업자가 처리할 메시지를 보관한다. 반복 처리에 실패한 메시지는 **실패 큐(DLQ)**로 보낼 수 있다. 이 실습은 표준 큐를 사용한다. [SQS 실패 큐](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)

</details>

## 1. 코드 검토자에게 도착한 CHG-042

| 항목 | 요청 내용 |
| --- | --- |
| 업무 규칙 | 주문 생성 후 24시간 이상이면 자동 처리를 멈추고 사유를 기록한다. 미처리 주문은 빠짐없이 대조할 수 있어야 한다. |
| 대상 | 가상 계정 `orders-prod`, 서울 리전, `live/prod/ap-northeast-2/orders-queue` |
| 모듈 | `orders-queue` 1.4.2 유지. [운영 루트](ARCHITECTURE.md)의 입력만 수정 |
| 대상 밖 | 실패 큐, 작업자 코드, 접근 정책, 다른 계정과 다른 서비스 |
| 판단 시각 | 2026년 12월 8일 12시 정각, 한국 시각 |

```diff
   retention_days = {
-    source = 4
+    source = 1
     dlq    = 14
   }
```

[입력 규칙](inputs/variables.tf)과 [시험 5개](inputs/tests/retention.tftest.hcl)를 비교한다. 제안한 값은 허용 범위에 있는가? `expect_failures`가 지정된 시험 세 개는 어떤 경우에 통과하는가?

## 2. 운영 계획에서 바뀌는 속성 찾기

[계획 발췌](evidence/plan-fragment.json)는 실습에 필요한 속성만 남긴 가상 JSON이다. 실제 계획 파일로 사용할 수 없다. 아래 요약도 해당 변경을 설명하기 위해 재구성했다.

```text
Plan: 0 to add, 1 to change, 0 to destroy.
```

1. `address`로 변경되는 큐를 찾고 `before`와 `after`의 보관 기간을 초에서 시간으로 바꾼다.
2. [AWS의 속성 변경 설명](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_SetQueueAttributes.html)에서 기존 메시지에 미치는 영향과 변경 전파 시간을 찾는다.
3. `after_unknown`에 보관 기간이 아직 미확정으로 표시됐다면 어떤 증거를 새로 받아야 할까?

## 3. 주문 기록과 대조하기

[가상 주문 5건](evidence/orders.csv)을 정오 기준으로 읽는다. `created_at_kst`는 주문 접수, `enqueued_at_kst`는 원본 큐에 메시지가 들어간 시각이다. `location`은 정오 현재 원본 큐(`source`), 실패 큐(`dlq`), 처리 완료 후 큐에서 제거(`completed`) 중 하나다. 빈칸은 해당 사건이 없음을 뜻한다.

- 주문별로 **주문 접수 후 경과 시간**과 **원본 큐에 들어간 후 경과 시간**을 따로 적는다.
- 정오에 이미 새 보관 한도를 넘은 원본 큐 메시지와, 변경이 전파되는 동안 한도에 도달할 수 있는 메시지를 찾는다. 이 시간 동안 작업자가 새로 처리하는 건은 없다고 가정한다.
- 주문이 접수된 지 하루가 지났는데도 메시지가 계속 남을 수 있는가? 실패 큐와 처리 완료 건은 어떻게 구분할까?
- 보관 기간을 다시 4일로 늘리는 방법으로 어떤 상황까지 복구할 수 있는지 기록한다.

## 4. 로컬에서 확인하기

**입력 시험** · Terraform CLI 1.7 이상 2.0 미만으로 저장소 루트에서 실행한다. 이 디렉터리는 변수와 검증식만 사용한다. 모든 시험은 `command = plan`이며 AWS 리소스와 원격 상태가 없다.

```sh
terraform -chdir=labs/terraform/enterprise/inputs fmt -check -recursive
terraform -chdir=labs/terraform/enterprise/inputs validate -no-color
terraform -chdir=labs/terraform/enterprise/inputs test -no-color
```

마지막 요약은 `Success! 5 passed, 0 failed.` 형식이다. [Terraform의 예상 실패 검사](https://developer.hashicorp.com/terraform/language/tests)

**계획 검토** · jq 1.7을 사용한다. [검토 필터](review.jq)가 삭제·교체, 보관 기간 단축 또는 미확정 값을 발견하는지 확인한다.

```sh
jq -r -f labs/terraform/enterprise/review.jq labs/terraform/enterprise/evidence/plan-fragment.json
```

이 필터는 검토할 큐만 출력한다. 결과가 비어도 배포를 승인하지 않는다. 실제 주문의 나이, 작업자 동작, 비용과 권한은 별도로 확인한다. [계획 JSON 형식](https://developer.hashicorp.com/terraform/internals/json-format)

## 5. 다음 당직자에게 넘기기

[검토 기록](CHANGE.md)에 결론을 먼저 쓴 뒤 [주문별 계산과 해설](DEBRIEF.md)을 연다. 완료 기준은 입력 검증 결과, 운영 실행 결정, 주문 처리 결과를 각각 설명하고, 요구사항을 달성할 수정안을 제시하는 것이다.

[서브넷 변경 심사](../change-management/README.md)에서는 주소를 유지하는 조건을, [배포 리허설](../delivery/README.md)에서는 승인한 계획이 바뀌었을 때의 중단 조건을 이어서 시험할 수 있다.
