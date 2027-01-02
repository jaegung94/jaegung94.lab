[실습실](README.md) · [FinOps와 클라우드 비용 관리](../02-devops-sre-platform/14-finops/README.md) · [Lab 홈](../README.md)

# AWS FinOps 실습

금요일 저녁 7시가 지나면 주문팀 개발 서버를 쓰는 사람이 없다. 그런데 같은 팀의 스테이징 서버에서는 밤 9시까지 배포 시험이 돈다. 월요일 아침에는 개발자가 출근하기 전에 로그인이 돼야 하고, 시험팀은 8시부터 새 버전을 확인해야 한다.

이번 실습에서는 **오늘 저녁에 멈춰도 되는 EC2를 고르고 다음 근무일에 업무가 가능한지 확인한다.** 첫 한 대가 통과하면 스테이징으로 넓힌다. 그 뒤에도 남는 비용을 찾아 인스턴스 크기, 디스크, 주소, 보관 규칙과 요금 약정을 차례로 검토한다.

## 목표와 실습 조건

- **기본 실습**은 아래 가상 자원 목록과 사건 기록으로 진행한다. 계정 없이도 대상 목록, 두 예약 설정안, 야간·출근 전 점검표와 후속 변경 기록을 작성할 수 있다. 각 단계의 답을 먼저 적고 풀이를 연다.
- **선택 관찰**은 조회가 허용된 테스트 계정에서 기존 설정을 읽는 데 한정한다. 생성·저장·활성화 버튼을 누르지 않는다. 권한이나 수집 자료가 없으면 ‘미확인’과 확인해 줄 담당자를 적는다.
- 아래 설정값은 별도 승인을 받은 운영자가 어떻게 구성할지 연습하는 예다. 계정·자원·시각·금액·판정 기준은 모두 가상이다. 실제 인스턴스를 중지하거나 자료를 삭제하지 않는다. 약정도 구매하지 않는다.

[주문 API](aws-observability.md)의 운영 환경은 그대로 둔다. 이번 대상은 주문팀이 개발과 배포 시험에 쓰는 **독립형 Linux EC2**다. 개발 계정 `dev-lab`과 스테이징 계정 `stage-lab`은 분리돼 있다. 리전은 서울(`ap-northeast-2`), 근무표는 한국 시각(KST, UTC+9)이다. 콘솔의 언어와 권한에 따라 메뉴가 다를 수 있다.

## 1. 오늘 밤 멈출 서버 찾기

### 먼저 사용 흔적을 확인한다

1. [Billing and Cost Management → Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)에서 지난 4주의 일별 비용을 연다. [연결 계정과 리전](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-filtering.html)을 고정하고 EC2 인스턴스 실행 항목을 사용 유형별로 나눈다. 같은 규격의 실행 시간과 비용을 각각 기록한다. 디스크·주소·전송 항목은 따로 둔다.
2. **EC2 → Instances**에서 인스턴스 ID, 태그, 상태, 유형, 가용 영역, 루트 장치, 연결 볼륨과 Auto Scaling 그룹 소속을 기록한다. 인스턴스 이름이 같아도 계정·리전·ID가 다르면 다른 대상이다.
3. **CloudWatch → Metrics**에서 해당 ID의 야간 CPU와 네트워크 추이를 연다. 배포 이력, 예약된 시험, 접속 기록과 같은 시간축으로 맞춘다. CPU가 낮아도 자정에 한 번만 도는 정산 작업이 있을 수 있다. 담당자가 중단 가능한 구간과 기동 후 시험을 확인해야 후보가 된다.

### 태그로 환경과 예약 동의를 구분한다

조직 담당자는 **AWS Organizations → Policies → Tag policies**에서 비운영 계정에 적용할 [태그 정책](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html)을 검토한다. 처음에는 표기와 허용값의 일치 여부를 보고, 상위 정책을 상속한 최종 결과와 기존 배포에 미칠 영향을 확인한다. 다음은 [태그 정책 문법](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_example-tag-policies.html)으로 작성한 검토용 예다. 강제 차단 옵션은 넣지 않았다.

```json
{
  "tags": {
    "environment": {
      "tag_key": { "@@assign": "Environment" },
      "tag_value": { "@@assign": ["dev", "staging"] }
    },
    "opsschedule": {
      "tag_key": { "@@assign": "OpsSchedule" },
      "tag_value": { "@@assign": ["dev-office", "stage-qa"] }
    }
  }
}
```

- `Environment`는 환경이다. `Service=order`와 `Owner`로 서비스와 담당자를 찾는다. [비용 배분 태그](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)로 볼 키는 청구 담당자가 활성화 여부와 [보고서 갱신 시점](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html)까지 확인한다. 비용 화면에 늦게 나타나도 EC2에 붙은 태그는 이미 예약에 쓰일 수 있다.
- `OpsSchedule`은 승인된 서버에만 붙이는 선택 태그다. 값이 없으면 예약에서 제외한다. 이미 가동 중인 예약에 이 태그를 추가하는 일도 [운영 변경 심사](terraform/change-management/README.md) 대상으로 잡는다. [태그를 쓰거나 지울 권한](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Using_Tags.html)을 담당 역할에 제한한다.
- 위 정책은 키와 값의 형식을 정한다. 필수 키 누락은 전체 목록과 대조하거나 기존 [AWS Config의 required-tags 규칙](https://docs.aws.amazon.com/config/latest/developerguide/required-tags.html)에서 `Environment`, `Service`, `Owner`를 확인한다. 예약에서 의도적으로 제외한 서버도 있으므로 `OpsSchedule`은 필수로 만들지 않는다.

### 실제로 선택되는 목록과 승인 목록을 맞춘다

다음은 금요일 낮의 가상 목록이다. 모두 `Service=order`다. 변경 요청 `FIN-021`에는 개발 서버 D1 한 대만 승인돼 있다. 스테이징은 다음 주 검토 대상이다.

| 별칭 | 계정 | Environment | Owner | OpsSchedule | 현재 상태와 사전 확인 |
| --- | --- | --- | --- | --- | --- |
| D1 | dev-lab | dev | api | dev-office | 실행 중. EBS 루트, 야간 작업 없음, 자동 기동 시험 통과 |
| D2 | dev-lab | dev | batch | dev-office | 실행 중. 오늘 23시 자료 변환 예약 |
| D3 | dev-lab | dev | api | 없음 | 실행 중. Auto Scaling 그룹 소속 |
| D4 | dev-lab | dev | 누락 | dev-office | 수동 중지 중. 복구 시험용으로 추정 |
| S1 | stage-lab | staging | qa | stage-qa | 실행 중. 평일 21시 시험 종료, 08시 첫 시험 |
| S2 | stage-lab | staging | qa | 없음 | 주말 연속 시험용 |
| P1 | prod | prod | api | dev-office | 운영 계정에 잘못 붙은 태그 |

**EC2 목록에서 계정과 리전을 먼저 고정하고 예약 태그 하나만 필터링한다.** 실행 상태, 환경이나 소유자로 더 좁히면 실제 스케줄러가 잡는 서버를 놓칠 수 있다. 표에서 개발 예약에 잡히는 서버를 모두 쓰고, 승인 목록과 차이가 있으면 설정을 보류한다.

<details>
<summary>선택 사항 · AWS CLI v2로 같은 목록을 읽는 방법</summary>

이미 구성된 읽기 전용 프로필이 있을 때만 참고한다. 아래는 macOS·Linux의 Bash나 zsh용이다. `dev-readonly`는 예시 이름이다. [호출자 조회](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)의 계정 번호를 승인 목록과 먼저 대조한다. 다르면 두 번째 조회를 진행하지 않는다.

```sh
aws sts get-caller-identity --profile dev-readonly --region ap-northeast-2 \
  --query Account --output text
```

```sh
aws ec2 describe-instances --profile dev-readonly --region ap-northeast-2 \
  --filters 'Name=tag:OpsSchedule,Values=dev-office' \
  --query 'Reservations[].Instances[].[InstanceId,State.Name]' --output json
```

첫 출력은 계정 번호 한 줄이다. 아래는 두 번째 [인스턴스 조회](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instances.html)에 [출력 필터](https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-filter.html)를 적용한 가상 JSON이다. 순서는 달라질 수 있다. 끝자리 1·2·4는 각각 D1·D2·D4를 나타낸다.

```json
[
  ["i-00000000000000001", "running"],
  ["i-00000000000000002", "running"],
  ["i-00000000000000004", "stopped"]
]
```

빈 배열이면 계정·리전·철자와 최근 태그 변경부터 확인한다. 조회 권한 오류는 대상 0건으로 기록하지 않는다. 터미널 출력이나 계정 번호를 공개 문서에 붙이지 않는다.

</details>

<details>
<summary>첫 승인에서 D1도 바로 진행할 수 없는 이유</summary>

현재 선택 결과는 **D1·D2·D4**다. D2는 변환 전에 멈추고 D4는 다음 시작 시각에 켜질 수 있다. 승인 명단만 고쳐서는 실제 선택 결과가 바뀌지 않는다. 태그 담당자가 D2·D4를 예약에서 제외하는 변경을 검토하고 다시 조회한 결과가 D1 하나일 때만 다음으로 간다. D4의 현재 중지 상태는 유지한다.

D3는 [Auto Scaling의 상태 확인](https://docs.aws.amazon.com/autoscaling/ec2/userguide/health-checks-overview.html) 때문에 중지한 인스턴스가 교체될 수 있다. 그룹의 용량 계획으로 따로 다룬다. P1은 계정 경계 밖에 있어 이번 구성으로 동작하지 않는다. 잘못된 태그는 운영 담당자에게 인계하고 다른 예약이 그 값을 쓰는지도 조사한다.

</details>

## 2. 개발과 스테이징의 가동 시간을 따로 설정하기

[AWS Systems Manager Quick Setup의 Resource Scheduler](https://docs.aws.amazon.com/systems-manager/latest/userguide/quick-setup-scheduler.html)를 사용한다. 이 기능은 지정한 계정·리전에서 **인스턴스 태그 키와 값 한 쌍**으로 EC2를 고른다. 위 태그 정책, 야간 작업표와 승인 번호를 자동으로 대조해 주지는 않는다.

### 예약을 만들기 전 확인할 것

- [EC2 중지와 시작 조건](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html)을 확인한다. 루트가 EBS인지, 인스턴스 스토어에 사라지면 안 되는 파일이 있는지, 중지 방지가 설정됐는지 본다. 자동 할당 공인 IPv4가 바뀌어도 접속할 수 있어야 한다. 보호 설정을 풀어 후보에 넣지 않는다.
- 서비스 소유자는 진행 중인 작업이 끝났는지, 부팅 시 앱이 자동으로 뜨는지, DB와 인증 서비스가 먼저 준비되는지 확인한다. 한 번의 정시 호출로 순서나 작업 종료를 보장할 수 없으면 제외한다.
- 플랫폼 담당자는 [Quick Setup을 구성할 권한과 생성되는 역할](https://docs.aws.amazon.com/systems-manager/latest/userguide/quick-setup-getting-started.html)을 검토한다. 암호화된 EBS를 쓴다면 예약 실행 역할에 해당 KMS 키를 사용할 권한이 있는지 확인한다. 사람이 직접 시작할 수 있다는 사실만으로 실행 역할까지 검증되지는 않는다.

### 콘솔의 입력란에 맞춰 두 설정안을 작성한다

**Systems Manager → Quick Setup → Resource Scheduler**를 찾는다. 기존 구성이 있다면 먼저 세부 정보에서 같은 값을 쓰는 예약이나 다른 자동화와의 충돌을 찾는다. 아래는 각 계정에서 따로 작성할 입력값이다.

| 입력란 | 개발 D1 | 스테이징 S1 |
| --- | --- | --- |
| Targets | Current account · dev-lab, 서울 리전만 | Current account · stage-lab, 서울 리전만 |
| Instance tag | `OpsSchedule` = `dev-office` | `OpsSchedule` = `stage-qa` |
| Schedule options | 한국 시각, 월~금 | 한국 시각, 월~금 |
| Start time | 08:00 | 07:30 |
| Stop time | 19:00 | 21:30 |
| 업무 검증 | 08:30까지 시험 계정 로그인과 주문 조회 성공 | 07:50까지 시험 준비 완료, 08:00 첫 시험 성공 |

마지막 행은 당직자의 점검 기준이다. 콘솔 **Summary**에서 시간대, 선택 요일, 태그, 대상 계정과 리전을 읽어 다른 동료가 작성한 대상 명단과 대조한다. 기본 실습은 여기서 입력표만 남긴다.

**생성 시각도 변경 계획에 넣는다.** 실제로 구성을 생성하면 그 시점의 시간표에 맞춰 즉시 켜지거나 꺼질 수 있다. 예를 들어 금요일 20시에 개발 구성을 만들면 다음 월요일까지 기다리지 않고 실행 중인 대상이 멈출 수 있다. 이 사례에서는 D1만 실행 중인 금요일 15시를 최초 변경 창으로 제안한다. 첫 중지와 다음 출근 전 검증이 통과하기 전에는 S1 구성을 만들지 않는다.

[구성 세부 정보](https://docs.aws.amazon.com/systems-manager/latest/userguide/quick-setup-using.html)에서 배포 상태와 대상별 오류를 기록한다. 배포가 성공했어도 아직 야간 중지나 다음 기동이 성공했다는 근거는 없다.

### 야간 시험과 휴일 예외 처리

1. 매일 마지막 배포 전에 서비스 담당자가 야간 시험 예약과 다음 날 근무표를 확인한다. 월~금 설정에는 평일 공휴일도 포함된다. 이번 팀은 예외 대상, 이유, 승인자, 원래 태그와 복원 기한을 변경 기록에 남긴다.
2. S1이 목요일 23시까지 필요하면 미리 승인받아 해당 인스턴스만 예약 대상에서 제외하는 안을 세운다. 21시 30분 전에 태그 조회로 제외를 확인한다. 제외한 동안에는 **다음 날 자동 시작도 빠진다.** 당직자가 시험 종료 후 상태와 금요일 07시 30분 기동 책임을 함께 맡는다.
3. 복원 기한에는 다른 예외가 없는지, 현재 상태가 가동 시간에 맞는지 확인하고 원래 태그와 대상 목록을 대조한다. 예약 시각 직전의 수정이나 이미 진행 중인 호출은 취소가 보장되지 않는다. 시간이 부족하면 작업을 조정하고 당직자에게 인계한다.

## 3. 금요일 중지부터 월요일 업무 복귀까지 확인하기

먼저 아래 세 화면에 같은 인스턴스 ID와 시각을 표시한다. 예약 동작, 서버 상태, 사용자 결과를 한 줄씩 연결한다.

| 확인 위치 | 남길 증거 | 잘못 해석하기 쉬운 점 |
| --- | --- | --- |
| [CloudTrail → Event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html) | 서울 리전에서 `StopInstances`와 `StartInstances`를 각각 조회한다. 대상 ID, 요청 시각, 역할 세션, 오류와 이벤트 ID를 대조한다. | 사람의 호출과 예약 역할의 호출을 구분한다. API가 요청을 받았어도 전환은 진행 중일 수 있다. |
| EC2 → Instances | [상태 전이](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-instance-state-changes.html)와 [상태 검사](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) 결과를 각각 기록한다. | `stopping`은 중지 완료 전이다. `running`이어도 앱은 초기화 중일 수 있다. |
| 기존 서비스 점검 화면 | 같은 서버로 연결된 시험 로그인, 주문 조회와 첫 예약 작업의 결과를 기록한다. | 다른 정상 서버가 대신 응답했다면 D1의 복귀 증거가 부족하다. |

### 당직 기록을 읽고 확대 여부를 정한다

아래는 D2와 D4를 제외한 뒤 받은 가상 기록이다. API 원문을 요약한 형식이다. 이 팀은 예정 시각 10분 뒤에도 목표 상태가 아니면 당직자가 조사하고, 업무 확인 시한을 넘기면 확대를 보류한다.

| 한국 시각 | 대상 | 기록 |
| --- | --- | --- |
| 금 18:50 | D1 | 활성 작업 없음. 예약 대상 재조회 결과 D1 한 대 |
| 금 19:00 | D1 | 예약 역할의 `StopInstances` 요청 접수 |
| 금 19:03 | D1 | EC2 상태 `stopped` |
| 금 19:10 | D2·D4 | D2는 실행 중, D4는 중지 유지. 두 대 모두 예약 역할의 변경 기록 없음 |
| 월 08:00 | D1 | 예약 역할의 `StartInstances` 요청 접수 |
| 월 08:06 | D1 | `running`, 시스템과 인스턴스 상태 검사 통과 |
| 월 08:15 | D1 | 로그인 성공, 주문 조회 실패. 앱 기록에 DB 연결 시간 초과 |
| 월 08:30 | D1 | 주문 조회 실패 지속 |

금요일에 어디까지 성공했는지, 월요일에 어느 계층부터 조사할지, S1 예약을 추가할지 먼저 적는다. CloudTrail의 UTC 원문에서 월요일 08시 호출은 **일요일 23시**다.

<details>
<summary>인계 문장과 실패 지점별 대응 보기</summary>

> FIN-021 · D1 중지와 시작은 확인했다. 월요일 08시 30분까지 주문 조회가 회복되지 않아 S1 확대를 보류한다. 앱 담당자가 DB 준비 시각과 연결 재시도를 확인한다. 당직자는 다음 중지 전에 D1의 예외 처리를 확인한다.

- **호출 기록이 없다.** 리전과 UTC 날짜, 기록 도착 지연, 구성 배포 상태와 당시 태그를 확인한다. 이미 원하는 상태였다면 호출이 불필요했을 수 있다. 상태가 다르면 수동 조작 이력도 본다.
- **호출이 실패했다.** 반환 오류에 따라 실행 역할, 중지 방지, 암호화 키 접근, 기동 용량을 구분한다. 강제 중지나 무한 재시도를 피한다. 출근 전 기동이 어렵다면 담당자가 승인된 대체 환경과 복구 절차를 선택한다.
- **서버만 정상이다.** D1처럼 앱이 실패하면 DB 준비 시각, 이름 해석, 접속 경로와 앱 시작 순서를 대조한다. 시간 초과 한 줄로 DB 장애를 확정하지 않는다. 서비스 정상화 후 동일 시험을 다시 하고 다음 중지·시작 한 주기까지 재검증한다.

</details>

**조건을 바꿔 본다.** 금요일 22시에 누군가 D1을 수동으로 다시 켰다면 토요일 새벽에도 꺼져 있을까? Resource Scheduler는 지정 시각에 동작한다. 그날의 중지 시각이 지났다면 수동 기동을 감지해 다시 끄지 않는다. 주말 실행 시간을 별도로 기록하고 사용 종료를 확인한 담당자에게 다음 조치를 요청한다.

## 4. 아침 점검이 끝나도 비용이 남는 이유 찾기

기동 장애를 해소하고 한 주기를 다시 확인한 뒤에 다음 변경을 검토한다. [EC2 상태별 과금](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)을 보면 일반 중지 상태에서도 연결된 EBS와 할당된 탄력적 IP 비용은 남을 수 있다. 먼저 **청구 항목과 자원 ID를 연결**한다. 실행 시간, 인스턴스 크기, 저장 공간을 한 번에 바꾸면 어떤 조치가 효과가 있었는지 구분하기 어렵다.

### 저사용 인스턴스의 크기 조정

개발 서버 D1의 근무 중 평균 CPU 사용률이 8%다. 이 정보만으로 16GiB 메모리의 서버를 8GiB로 줄여도 될까?

1. [Compute Optimizer → EC2 instances](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html)에서 D1의 권장 유형, 분석 기간, 성능 위험과 예상 사용률을 확인한다. 기능이 켜져 있지 않거나 권장이 없으면 기존 CloudWatch 자료의 범위를 적는다. 실습을 위해 새로 활성화하지 않는다.
2. 동일한 빌드가 실행된 시간을 골라 CPU 최대치, 네트워크, EBS 처리량·대기, 메모리와 빌드 완료 시간을 겹쳐 본다. 야간 중지 구간의 결측을 0으로 채우지 않는다. Linux에서 [CloudWatch 에이전트의 메모리 지표](https://docs.aws.amazon.com/compute-optimizer/latest/ug/ec2-metrics-analyzed.html)를 쓴다면 `CWAgent`의 `mem_used_percent`와 인스턴스 차원을 대조한다. 수집하지 않은 지표는 ‘미확인’이다.
3. **EC2 → Instance types**에서 후보의 아키텍처, vCPU·메모리, 네트워크·EBS 한도와 드라이버 호환성을 확인한다. 기존 유형, AMI, 볼륨, 설정 원본과 복귀에 필요한 용량을 기록한다.
4. [유형 변경 절차](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/change-instance-type-of-ebs-backed-instance.html)를 별도 변경으로 작성한다. 독립형 EBS 루트 서버라면 작업 종료 확인 → 중지 완료 확인 → **Actions → Instance settings → Change instance type**에서 후보 선택 → 기동과 상태 검사 → 동일 빌드 재시험 순이다. 코드로 관리하는 자원은 [변경 계획 검토](terraform/change-management/README.md)를 거쳐 설정 원본과 일치시킨다.

<details>
<summary>두 가지 추가 자료를 보고 결정하기</summary>

- 첫 자료에는 빌드 중 메모리 사용량이 11GiB로 찍혔다. 8GiB 후보는 보류한다. 최대 메모리를 줄일 수 있는 빌드 설정이나 메모리 용량을 유지하는 다른 유형을 조사한다.
- 별도 후보의 가상 시험에서 같은 빌드가 12분에서 19분으로 늘었다. 팀의 허용 시간은 15분이다. 확대를 중단하고 기존 유형으로 복귀한 뒤 빌드 시간과 결과물, 다음 예약을 다시 확인한다. 이전 유형을 바로 확보할 수 없다면 준비한 대체 서버로 시험을 넘긴다.

기록에는 권장 절감액과 실제 시험 결과를 분리한다. 이 두 후보에서 확정한 절감액은 없다.

</details>

### 미사용 EBS 볼륨과 탄력적 IP 정리

**EC2 → Elastic Block Store → Volumes**에서 상태가 `available`인 항목을 고른다. **EC2 → Network & Security → Elastic IPs**에서는 연결 ID와 네트워크 인터페이스가 없는 주소를 찾는다. 아래 각 항목에 ‘보존’, ‘추가 조사’, ‘정리 승인 요청’ 중 하나를 적는다.

| 가상 자원 | 받은 자료 | 다음에 열어 볼 기록 |
| --- | --- | --- |
| V1 | D1이 중지된 동안에도 `in-use` | D1의 블록 장치 매핑과 볼륨 ID |
| V2 | 3주째 `available`, 폐기된 빌드 서버의 작업 디스크 | 마지막 분리 시각, 소유자, 폐기 요청과 복구 시험 |
| IP1 | 연결 없음, 외부 시험 기관의 허용 목록에 등록 | 재해 복구 문서, DNS와 상대 기관의 변경 확인 |
| IP2 | 연결 없음, 종료한 시험 환경의 주소 | 할당 ID, 이전 연결, NAT·네트워크 인터페이스, 배포 코드와 예약 대장 |

1. 담당자가 **현재 연결과 최근 변경 이력**을 대조한다. [EBS의 available 상태](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-deleting-volume.html)는 현재 미연결을 뜻한다. 생성일을 분리일로 쓰지 않는다. CloudTrail에서 `DetachVolume` 또는 `DisassociateAddress`를 조사하고 기록이 없으면 마지막 사용 시점을 미확인으로 남긴다.
2. **볼륨**은 보존 의무와 재사용 계획을 먼저 확인한다. 복구가 필요하면 [스냅샷](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html)의 완료 상태, 암호화 키 접근, [새 볼륨으로 복원한 시험](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)과 파일 검증 결과를 요청한다. 승인 문서에는 보관 기한과 스냅샷 비용도 넣는다. [볼륨 삭제](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-deleting-volume.html) 후 원래 ID를 다시 붙일 수는 없다.
3. **탄력적 IP**는 [연결을 해제해도 할당 비용이 남는다](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html). 주소와 할당 ID를 모두 대조한다. [반납한 주소를 다시 확보하지 못할 수 있으므로](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-instance-addressing-eips-releasing.html) 외부 허용 목록과 고정 출구의 대체 경로까지 확인한다.
4. 정리 승인이 났다고 가정하고 검증표를 쓴다. 인벤토리에서 해당 ID가 빠졌는지, 원래 서비스와 외부 연결이 정상인지, 갱신된 비용 자료에서 해당 저장량·주소 시간이 줄었는지 순서대로 확인한다. 삭제와 반납은 이 실습에서 실행하지 않는다.

<details>
<summary>보존해야 할 자원과 승인 조건 보기</summary>

V1은 중지된 서버에 연결된 디스크이므로 보존한다. V2는 담당자와 복구 기록이 확인되기 전까지 추가 조사다. IP1은 외부 기관이 새 출구 주소를 승인하고 통신을 확인하기 전까지 보존한다. IP2는 배포 코드와 예약 대장에서도 사용처가 없고 소유자가 확인했을 때만 반납 승인을 요청한다.

</details>

## 5. 시험 산출물의 S3 보관 주기 조정하기

시험팀은 큰 빌드 파일을 첫 한 달 동안 자주 내려받고 이후에는 가끔 재현 시험에 쓴다. 90일이 지나면 폐기할 수 있다고 한다. 같은 버킷의 감사 자료는 보존해야 한다.

1. [S3 → 대상 버킷 → Management → Lifecycle rules](https://docs.aws.amazon.com/AmazonS3/latest/userguide/how-to-set-lifecycle-configuration-intro.html)에서 기존 규칙의 범위와 중복을 확인한다. 버전 관리, Object Lock과 보존 예외를 확인하고 기존 목록에서 키, 크기, 생성 시점, 저장 등급, 읽기 빈도를 대조한다. 읽기 이력이 없다면 ‘접근 없음’으로 간주하지 않는다.
2. 검토안에 이름 `dev-build-retention`, 접두사 `dev/builds/`, 현재 버전의 **생성 후 30일에 Standard-IA 전환**, **생성 후 90일에 만료**를 적는다. 두 날짜는 모두 생성 시점부터 센다. 첫 검토에서는 전환과 만료를 따로 심사한다.
3. [전환 조건](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-transition-general-considerations.html)과 [저장 등급별 최소 보관 비용](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)을 확인한다. Standard-IA는 최소 30일의 저장 요금과 검색 비용을 고려한다. 작은 파일이 많으면 전환 요청 비용까지 비교한다. 다음 표에서 규칙을 적용하자마자 영향을 받을 키를 찾는다.

| 키 | 현재 상태 | 예상 결과 |
| --- | --- | --- |
| `dev/builds/a.zip` | 45일, 2GiB, Standard | 전환 대상. 전환 후 등급과 재현 시험의 읽기 결과 확인 |
| `dev/builds/b.zip` | 110일, 1GiB, Standard | 이미 만료 대상. 소유자 재확인 전 만료 규칙 보류 |
| `dev/builds/info.json` | 45일, 8KiB, Standard | 새 규칙의 기본 소형 객체 제한에서는 전환 제외. 90일 만료 조건은 별개 |
| `audit/builds/c.zip` | 120일, 1GiB | 이번 접두사 밖이다. 기존 다른 규칙의 적용 여부도 확인 |

[기존 객체에도 규칙이 적용된다](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html). 전환을 검토할 때는 동일 접두사의 기존 대상 수와 총용량을 먼저 적고, 제한된 시험 범위에서 다음 목록의 저장 등급과 다운로드 성공 여부를 비교하는 계획을 세운다. 정책 저장 직후의 화면만으로 처리 완료를 판정하지 않는다.

[버전 관리가 켜진 버킷에서 현재 버전 만료](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html)는 삭제 마커를 남길 수 있다. 이전 버전의 저장 비용을 별도로 확인하고 보존 승인이 없으면 이전 버전 영구 삭제는 제외한다. 범위가 틀렸다면 후속 처리를 막기 위해 해당 규칙의 중지를 요청하고 처리된 키와 남은 버전을 대조한다. 규칙을 꺼도 이미 전환한 등급이나 영구 삭제한 데이터가 저절로 복원되지는 않는다.

## 6. 예산 초과와 평소에 없던 지출을 따로 받기

청구 담당자에게 개발·스테이징 계정의 기존 예산과 비용 이상 모니터 목록을 요청한다. 아래 예에서는 조직 관리 계정의 청구 담당자가 두 계정을 볼 수 있다. 중복 알림을 만들지 않도록 기존 필터, 통화, 수신자와 마지막 수신일을 먼저 기록한다.

| 구분 | 콘솔에서 대조할 설정 예 | 운영자가 받을 때 할 일 |
| --- | --- | --- |
| [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) | 월간 비용 예산 1,000달러. [연결 계정 필터](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create-filters.html)에 두 비운영 계정만 포함. 실적 80%, 예측 100% 초과 알림을 별도로 설계 | 실적은 서비스 담당자가 누계와 잔여 작업을 대조한다. 예측은 재무 담당자와 행사·시험 일정을 확인한다. |
| [Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/getting-started-ad.html) | Cost monitors에서 Linked account를 선택하고 Customer managed로 두 계정을 지정한다. Alert subscriptions에 모니터를 연결하고 총비용 영향 30달러 기준의 일별 요약 이메일을 지정한다. | 담당자가 이상 시작일, 실제·예상 비용 차이, 계정·서비스·리전·사용 유형을 확인하고 배포 기록과 비교한다. |

**두 경로를 따로 검증한다.** Budgets의 비용 기준과 제외 항목을 Cost Explorer에 맞추고 실제 수신 주소, 알림 유형과 마지막 도착 기록을 확인한다. 예측이 비어 있으면 [과거 자료가 충분한지](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-forecast.html)부터 본다. 이상 알림은 모니터가 구독에 연결돼 있는지와 탐지 목록의 비용 영향, 수신 기록을 대조한다. 기존 메일이 없다면 전달은 ‘미검증’이다. 알림 시험을 위해 자원을 늘리거나 수신자를 추가하지 않는다.

**가상 사건**으로 월 누계 620달러, 월말 예상 920달러인데 스테이징에서 예상보다 48달러 더 든 이상 항목이 탐지됐다고 하자. 어떤 기록을 먼저 열까?

<details>
<summary>예산 아래에서도 조사할 지출 보기</summary>

두 예산 조건은 아직 충족하지 않았다. 탐지된 48달러는 예시 구독 기준을 넘는다. 탐지 항목의 비용 발생 구간을 KST로 바꿔 S1의 야간 예외와 대조한다. EC2 실행 시간이 원인이면 예약 호출과 수동 기동을, 스토리지라면 V2와 스냅샷 보관량부터 본다. 시간대가 겹친다는 사실만으로 원인을 확정하지 않는다.

[비용 이상 탐지](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)에는 청구 자료 반영과 탐지 지연이 있고 일별 요약도 나중에 온다. 월요일 아침 기동 실패는 앞의 EC2·서비스 점검으로 찾는다. 비용 알림만으로 서버를 자동 중지하지 않는다.

</details>

## 7. 조정 후에도 매시간 남는 사용량으로 약정 검토하기

예약 운영과 크기 조정이 안정된 뒤 [Billing and Cost Management → Savings Plans → Recommendations](https://docs.aws.amazon.com/savingsplans/latest/userguide/purchase-rec.html)에서 기존 권고의 산출 시점, 계정 범위, 약정 종류·기간, 결제 방식과 분석 기간을 적는다. 조정 이전의 야간 실행이 포함된 권고는 새 기준으로 사용하지 않는다.

1. 기존 시간별 [비용 및 사용 보고서](https://docs.aws.amazon.com/cur/latest/userguide/what-is-cur.html)에서 같은 조직 범위의 약정 대상 사용량을 본다. 평일 낮, 야간, 주말과 일시적인 시험 부하를 나눈다. 한 달의 누적 보고서 여러 판본을 합산하지 않는다. 시간별 근거가 없으면 구매 판단은 보류한다.
2. [약정 사용률](https://docs.aws.amazon.com/savingsplans/latest/userguide/ce-sp-usingPR.html)은 약속한 금액 중 실제 쓴 비율이고, [적용률](https://docs.aws.amazon.com/savingsplans/latest/userguide/ce-sp-usingCR.html)은 약정 대상 사용 비용 중 약정으로 충당한 비율이다. 기존 약정과 공유 범위를 확인한다. 미사용 약정이 생기는 시간대와 일반 요금을 더 내는 시간대를 분리한다.
3. [Compute Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html)의 [시간별 약정](https://docs.aws.amazon.com/savingsplans/latest/userguide/sp-applying.html)은 남은 금액을 다음 시간에 넘길 수 없다. D1과 S1이 밤에 꺼지고 다른 적격 부하도 없다면 낮의 최대 사용량에 맞춘 구매는 보류한다. 야간에도 남는 서비스가 있다면 소유자에게 이전·종료 계획을 확인하고 그 범위만 별도 검토에 올린다.

**산출물**은 권고의 기준일, 조정 후 관찰 기간, 야간·주말의 사용 근거, 기존 약정 만기, 구매 보류 또는 검토 사유다. 장바구니 추가나 구매는 진행하지 않는다.

## 8. 결과를 남기고 원래 상태로 돌아갈 준비하기

아래 양식을 대상별로 복사한다. 실제 계정 번호, IP와 원본 로그는 조직의 보호된 기록에만 두고 공개 자료에는 별칭을 쓴다.

| 변경 번호와 대상 | 전후 설정·관찰 기간 | 확인한 증거 | 판정과 복구 기준 | 담당자·다음 확인 |
| --- | --- | --- | --- | --- |
| FIN-021 · D1 | 상시 가동 → 평일 08:00~19:00 | 금요일 중지, 월요일 기동, 주문 조회 실패 | 확대 보류. 업무 복귀와 다음 주기 재확인 필요 | 앱 담당자와 당직자, 다음 중지 전 |
|  |  |  |  |  |

**다음 주에 비용 화면을 다시 연다.** 첫 단계에서 기록한 계정·리전·사용 유형과 같은 조건으로 비교한다. 가령 D1이 금요일에 중지된 뒤 주말 내내 꺼져 있었는데 같은 규격의 주말 사용 시간이 그대로라고 하자. 보고서가 주말까지 갱신됐는지 먼저 확인한다. 이어 같은 계정에서 새로 시작한 다른 인스턴스가 있는지 찾는다. 자원별 기록이 없으면 계정 합계만으로 D1의 절감액을 확정하지 않는다.

- **매일** 승인 목록과 실제 태그 대상, 야간 예외의 만료, 첫 업무 성공 시각을 대조한다. 아침에 문제가 생기면 비용 검토보다 서비스 복귀를 먼저 맡긴다.
- **매주** 같은 요일·시험 규모로 변경 전후 실행 시간, 누락된 시험, 빌드 시간과 남은 EBS·주소 비용을 비교한다. [공용 비용 배분](https://www.finops.org/framework/capabilities/allocation/)이 바뀐 금액과 실제 청구 변화를 구분한다. 약정이 남아 실행 시간만 줄었다면 두 결과를 그대로 기록한다.
- **월 마감**에는 예측과 확정 비용의 차이, 미소유 자원, 반복되는 야간 예외와 미사용 약정을 확인한다. 예외가 매주 반복되면 해당 환경의 근무표와 준비 시간을 다시 검토한다.

기본 실습은 기록을 남기면 끝난다. 실제로 생성하거나 철거할 자원은 없다. 별도 환경의 운영 계획에는 **예약 해제와 서버 상태 복구를 두 항목으로** 넣는다. 대상 목록과 원래 상태를 먼저 보관하고, 공유 예약이라면 한 대의 예외 때문에 전체 구성을 지우지 않는다. 전용 구성을 폐기할 때는 [Quick Setup의 구성 삭제 절차](https://docs.aws.amazon.com/systems-manager/latest/userguide/quick-setup-using.html)와 배포 대상 제거 결과를 확인한다. 예약을 없애도 이미 중지된 서버가 켜지지는 않는다. 승인된 가동 상태, 태그, 첫 업무와 다음 예약 시각에 불필요한 호출이 없는지까지 대조한다.

[다음 실습 · AWS 보안 아키텍처 설계](aws-security-architecture.md) · [실습실로 돌아가기](README.md)
