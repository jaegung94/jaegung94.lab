[jaegung94.lab](../../../README.md) / [Automation](../../automation/README.md) / [Ansible 서버 운영](README.md)

# 대상 선정과 자료 취합

2,000대 일일 점검 결과를 실제로 대조하는 과정은 [자산 수집 시나리오](scenarios/collection.md)에서 따라갈 수 있다.

## 1. 누가 대상인지 먼저 확정한다

AWS에서는 계정·리전별 읽기 역할로 `amazon.aws.aws_ec2` 인벤토리를 갱신한다. EC2 인스턴스 ID를 호스트 이름으로, 사설 IP를 접속 주소로 쓰면 교체된 서버를 이전 서버와 구분할 수 있다. `Environment`, `ServiceCode`, `Role`과 가용 영역(AZ)을 그룹으로 만들고 운영 원장에는 소유 팀·클러스터·정비 창도 연결한다. 온프레미스는 CMDB 자산 ID와 접속 주소를 같은 방식으로 매핑한다. SSH 호스트 키를 확인하고 사설망에 접근 가능한 실행 노드에서 수집 계정을 사용한다. 패키지 변경 작업에만 별도의 권한 상승을 적용한다. [Ansible 인벤토리](https://docs.ansible.com/projects/ansible/latest/inventory_guide/intro_inventory.html) · [EC2 플러그인과 의존성](https://docs.ansible.com/projects/ansible/latest/collections/amazon/aws/aws_ec2_inventory.html)

실행 전에 **원장에 있어야 할 ID**와 **이번 인벤토리가 반환한 ID**의 차집합을 구한다. 예를 들어 운영 2,000대 중 12대에 서비스 태그가 빠졌다면 태그 필터를 통과한 1,988대에 모두 접속해도 12대는 여전히 조사 대상이다. 중지·폐기·신규 편입·태그 누락을 원장 기준 시각과 함께 기록한다. 패치 대상은 승인한 시점의 ID 목록을 고정하고, 실행 직전 교체되거나 새로 생긴 ID는 별도로 검토한다.

## 2. 필요한 항목만 읽는다

| 질문 | 수집 방법 | 주기 예시 |
|---|---|---|
| 어느 OS·아키텍처·커널이 실행 중인가? | `setup`에서 distribution·platform만 수집하고 필수 필드만 반환 | 매일, 패치 전후 |
| 특정 패키지가 어느 버전인가? | RPM 계열은 `rpm -q`, Ubuntu는 `dpkg-query`. 전체 설치 목록이 필요하면 `package_facts` | 보안 공지 대상에 수시, 전체 목록은 주간 |
| 서비스가 동작하는가? | `service_facts`로 프로세스 관리자 상태를 읽고 외부에서 업무 요청으로 별도 확인 | 변경 전후 |
| 특정 설정·로그 파일이 필요한가? | `fetch`로 승인된 경로만 수집. 기본 호스트별 디렉터리를 유지해 같은 이름의 파일 충돌 방지 | 조사 대상과 기간을 한정 |

`gather_subset`은 수집 작업을 줄이고 `filter`는 반환할 필드를 고른다. 전체 패키지 목록은 호스트당 여러 버전을 포함할 수 있다. 비교에는 패키지명·버전·릴리스·아키텍처를 사용한다. 캐시를 쓸 때는 수집 시각과 만료 시간을 표시하고, 변경 판정에는 해당 실행에서 읽은 값을 사용한다. [setup](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/setup_module.html) · [package_facts](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/package_facts_module.html) · [service_facts](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/service_facts_module.html) · [fetch](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/fetch_module.html)

## 3. OS·커널 보고서를 만든다

아래 명령은 `labs/cloud/ansible-test-1/`에서 시작한다. README의 첫 실습에서 준비한 Ansible 실행 환경을 사용한다. Bash 예시는 현재 PC 한 대에서 수집과 집계를 시험한다. 실제 인벤토리로 바꿀 때는 `inventory`에 검토한 인벤토리 경로, `scope`에 대상 그룹을 넣는다. 예를 들어 웹 역할과 결제 서비스의 교집합은 `web:&svc_pay`다. 출력 경로는 제어 노드에 매 실행 새로 만든다. [실행 환경 준비](README.md) · [수집 플레이북](collect.yml)

```bash
umask 077
run_dir=$(mktemp -d "${TMPDIR:-/tmp}/fleet-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
echo 'localhost ansible_connection=local' > "$run_dir/lab.ini"
inventory="$run_dir/lab.ini"
scope='all'
ansible -i "$inventory" "$scope" --list-hosts
ansible-playbook -i "$inventory" collect.yml --limit "$scope" -f 20 \
  -e "report_path=$run_dir/fleet.jsonl"
```

플레이북은 조회 결과를 모은 뒤 제어 노드에서 JSON Lines 파일을 한 번 쓴다. 호스트마다 같은 CSV에 동시에 덧붙일 때 발생하는 기록 손실을 피할 수 있다. 한 줄은 한 호스트이며 `host`, `status`, `os`, `version`, `kernel`, `arch`를 담는다. `unreachable`은 접속 실패, `failed`는 모듈 실패, `incomplete`는 필수값 누락이다. 실패 행도 파일에 남긴 뒤 플레이북을 실패로 종료한다. 대상이 0대이거나 실행이 중단돼 새 보고서가 없으면 작업을 미완료로 기록한다. [Ansible 병렬 실행과 위임](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_delegation.html)

```bash
# jq로 상태별 대수와 재조사 대상 ID 출력
jq -s 'group_by(.status) | map({status: .[0].status, count: length})' "$run_dir/fleet.jsonl"
jq -r 'select(.status != "ok") | .host' "$run_dir/fleet.jsonl" > "$run_dir/retry-hosts.txt"

# 원장에서 같은 범위·시각으로 내보낸 expected-ids.txt는 한 줄에 자산 ID 하나
LC_ALL=C sort -u expected-ids.txt > "$run_dir/expected.sorted"
jq -r '.host' "$run_dir/fleet.jsonl" | LC_ALL=C sort -u > "$run_dir/observed.sorted"
LC_ALL=C comm -23 "$run_dir/expected.sorted" "$run_dir/observed.sorted"  # 누락
LC_ALL=C comm -13 "$run_dir/expected.sorted" "$run_dir/observed.sorted"  # 예상 밖
```

예상 2,000대, 보고서 1,988행, 성공 1,980대, 미접속 7대, 모듈 실패 1대이면 **전체 수집률은 99.0%(1,980/2,000)** 이다. 누락 12대는 인벤토리 편입부터, 미접속 7대는 네트워크·SSH 인증부터, 모듈 실패 1대는 작업 로그와 원격 Python부터 확인한다. 원인 조치 후 `--limit @대상파일`로 해당 ID만 새 실행 디렉터리에 재수집한다. 최초 보고서와 재시도 보고서를 실행 ID로 연결한다.

예약 작업에서는 JSONL을 접근이 제한된 저장소에 올리고 실행 ID·UTC 시각·인벤토리 범위·플레이북 버전·원장 스냅샷을 함께 보관한다. CMDB에는 ID별 마지막 성공 값과 마지막 시도 상태를 각각 저장한다. Controller/Runner를 사용하면 작업 이벤트에서 실패 호스트와 태스크를 연결할 수 있다. 실행 노드가 임시 컨테이너이면 종료 전에 결과를 영구 저장소로 전송한다. [Ansible Runner 실행 산출물](https://docs.ansible.com/projects/runner/en/stable/intro/)
