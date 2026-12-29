[jaegung94.lab](../../../../README.md) / [Automation](../../../automation/README.md) / [Ansible 서버 운영](../README.md)

# 아침 자산 보고서에서 20대의 커널을 확인할 수 없을 때

매일 09:00(KST)에 운영 Linux 서버의 OS와 실행 중인 커널을 집계한다고 가정한다. 오늘은 자산 원장에 2,000대가 있는데 수집에 성공한 서버가 1,980대다. 패치 담당자는 어떤 서버의 커널이 확인됐는지, 나머지 서버는 언제 다시 확인할 수 있는지 알아야 한다. 아래 대수와 결과는 이 판단 과정을 설명하기 위한 가상 사례다.

## 첫 수집에서 어디까지 확인했나

운영자는 09:00 기준 운영 계정·리전의 대상 ID를 원장에서 내보냈다. 같은 범위의 EC2 인벤토리를 대상으로 `collect.yml`을 실행했다. 보고서는 1,988행을 기록했고, 필수 항목을 수집하지 못한 호스트가 있어 플레이북의 마지막 검사는 실패했다. 원장에 없는 ID와 중복 ID는 각각 0개였다. [수집 실행과 상태별 집계](../collection.md) · [수집 플레이북](../collect.yml)

| 09:00 기준 자산의 상태 | 대수 | 확인한 근거와 조치 |
|---|---:|---|
| OS·버전·커널·아키텍처 수집 완료 | 1,980 | 보고서에서 `status=ok`인 ID와 원장 ID가 일치했다. 이 호스트들의 관측값은 그대로 사용한다. |
| 인벤토리에서 누락 | 12 | 원장 ID로 EC2를 조회하니 모두 실행 중이었고 `ServiceCode` 태그가 없어 인벤토리 필터에서 빠졌다. 소유 팀이 원장과 대조해 태그를 보완하고 인벤토리를 갱신한다. |
| 접속 실패 | 7 | `unreachable` 호스트의 작업 로그와 정비 일정을 대조했다. 5대는 정비 중 일시적으로 접속이 끊겼고 2대는 정비 창이 계속된다. 전자는 정비 종료 후, 후자는 담당 팀이 복귀를 확인한 뒤 다시 조회한다. |
| 모듈 실행 실패 | 1 | `failed` 호스트에는 SSH 연결이 됐다. 작업 로그에서 인벤토리에 지정한 Python 경로가 대상 이미지와 다름을 확인하고 해당 호스트의 경로를 바로잡는다. |

**최초 수집률은 99.0%(1,980/2,000)** 이다. 실패 행만 추리면 8대가 나온다. 나머지 12대는 첫 보고서에 행 자체가 없으므로 고정한 원장 목록을 기준으로 재수집 대상을 만든다.

## 원장에서 성공 ID를 빼고 다시 조회한다

아래 명령은 `labs/cloud/ansible-test-1/`에서 실행한다. `run_dir`에는 첫 수집 디렉터리의 절대 경로, `inventory`에는 갱신한 운영 인벤토리 경로를 지정한다. `expected.sorted`는 최초 원장 스냅샷을 `LC_ALL=C sort -u`로 정렬한 한 줄당 한 ID의 파일이다. 이 예시에서는 인벤토리의 호스트 이름과 원장 ID가 같다.

```bash
jq -r 'select(.status == "ok") | .host' "$run_dir/fleet.jsonl" |
  LC_ALL=C sort -u > "$run_dir/ok.sorted"
LC_ALL=C comm -23 "$run_dir/expected.sorted" "$run_dir/ok.sorted" > "$run_dir/retry.ids"
ansible -i "$inventory" all --limit "@$run_dir/retry.ids" --list-hosts
```

목록에 20대가 모두 나오는지 확인한다. 12대가 계속 빠지면 태그와 인벤토리 갱신 시각을 다시 확인한다. 이 사례에서는 정비가 끝난 5대와 Python 경로를 수정한 1대까지 조치를 마쳤다. 계속 정비 중인 2대는 담당자와 재점검 시각을 기록하고 이번 재수집에서 제외한다. 운영자가 그 두 ID를 `deferred.ids`에 한 줄씩 기록한 뒤, 다음과 같이 나머지 18대만 재수집한다.

```bash
retry_dir=$(mktemp -d "$run_dir/retry-XXXXXX")
LC_ALL=C sort -u "$run_dir/deferred.ids" > "$retry_dir/deferred.sorted"
LC_ALL=C comm -23 "$run_dir/retry.ids" "$retry_dir/deferred.sorted" > "$retry_dir/ready.ids"
ansible -i "$inventory" all --limit "@$retry_dir/ready.ids" --list-hosts
ansible-playbook -i "$inventory" collect.yml --limit "@$retry_dir/ready.ids" \
  -e "report_path=$retry_dir/fleet.jsonl"
```

## 패치 담당자에게 무엇을 인계하나

18대의 재수집 결과가 모두 `ok`였다. 원장의 같은 ID에 대해 가장 최근 시도의 결과를 반영하면 **2,000대 중 1,998대 확인(99.9%), 2대 확인 대기**다. 인계 자료에는 첫 보고서와 재수집 보고서, 대상 원장의 기준 시각, 정비 중인 2대의 ID·담당 팀·다음 조회 시각을 남긴다. 패치 대상 선정에는 확인된 1,998대의 커널 값을 쓰고, 나머지 2대는 정비 종료 후 새 관측값이 들어왔을 때 판정한다.
