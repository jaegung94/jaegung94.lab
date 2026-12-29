[jaegung94.lab](../../../README.md) / [클라우드와 자동화](../README.md)

# Ansible로 Linux 서버 2,000대 운영하기

> **첫 질문**　[원장에는 2,000대, 보고서에는 1,988대가 있다. 빠진 12대는 어디에서 찾을까?](scenarios/collection.md)

[로컬 수집 실습](#로컬-수집-실습) · [수집과 재시도](collection.md) · [패키지와 패치](maintenance.md) · [Ansible 기초](../ansible-practice/README.md)

어느 서버를 다시 조회하고, 한 번에 몇 대까지 재부팅해도 될까? 세 가지 운영 사례에서 **작업 대상과 현재 상태를 대조하고, 완료를 판단할 근거**를 남겨 본다.

이 가이드는 EC2와 사내 Linux 서버를 관리하는 운영팀을 위해 작성했다. OS·커널 수집은 포함된 플레이북으로 실습할 수 있다. 설치와 패치는 Amazon Linux 2023 사례를 중심으로 설명하고, RHEL 9와 Ubuntu LTS의 패키지·재부팅 판단 기준도 함께 다룬다.

## 운영 시나리오

아래 세 사례는 독립적인 가상 상황이다. 대수·관찰 시간·중단 기준은 각 사례의 서비스 조건에 맞춰 정했다.

| 운영 사례 | 확인할 결과 |
| --- | --- |
| [OS와 커널 수집](scenarios/collection.md) | 2,000대 중 1,980대의 수집에 성공했다. 인벤토리에서 빠진 12대와 수집에 실패한 8대를 찾아 재시도 대상을 정한다. |
| [점검 도구 배포](scenarios/package-rollout.md) | 결제 웹 서버 48대 중 `jq`가 없는 12대를 선별한다. 패키지 미러가 HTTP 503을 반환한 한 대는 설치 상태를 다시 확인한다. |
| [커널 패치와 복구](scenarios/kernel-patch.md) | 결제 API 12대 중 두 번째 서버가 새 커널로 부팅한 뒤 거래 조회에 실패한다. 배포를 중단하고 서비스 복구 대수와 패치 완료 대수를 따로 집계한다. |

## 로컬 수집 실습

먼저 내 Linux 한 대에서 OS와 커널 정보를 한 줄로 기록해 본다. [수집 플레이북](collect.yml)이 호스트 정보를 읽고 [보고서 템플릿](templates/fleet.jsonl.j2)이 서버마다 JSON 한 줄을 만든다.

저장소 최상단에서 다음 폴더로 이동한다.

```bash
cd labs/cloud/ansible-test-1
```

Linux 제어 노드에서 Bash와 `ansible-playbook`을 사용한다. 예제 환경은 Python 3.12와 ansible-core 2.21.x 조합이다. 아래 인벤토리에는 로컬 호스트 한 대만 들어가므로 AWS 계정이나 운영 서버 접속 정보 없이 실습할 수 있다. [Ansible의 Python 지원 범위](https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html#ansible-core-support-matrix)

<details>
<summary>Ansible을 처음 설치한다면 가상환경 준비하기</summary>

```bash
python3.12 -m venv ~/.venvs/ansible-fleet
source ~/.venvs/ansible-fleet/bin/activate
python -m pip install 'ansible-core>=2.21,<2.22'
```

</details>

아래 명령은 로컬 호스트만 조회하고 수집 결과를 임시 디렉터리에 저장한다.

```bash
run_dir=$(mktemp -d)
echo 'localhost ansible_connection=local' > "$run_dir/lab.ini"
ansible-playbook -i "$run_dir/lab.ini" collect.yml \
  -e "report_path=$run_dir/fleet.jsonl"
cat "$run_dir/fleet.jsonl"
```

성공하면 JSON 한 줄에 `host`, `status`, `os`, `version`, `kernel`, `arch`가 나온다. `host`가 `localhost`, `status`가 `ok`인지 확인하고, `kernel` 값을 같은 호스트의 `uname -r` 결과와 비교한다. 여러 대에 적용할 때는 인벤토리를 바꾸고 고유 호스트 ID 기준으로 원장과 결과를 대조한다. [수집 플레이북](collect.yml) · [인벤토리 구성·상태별 집계·재시도 방법](collection.md)

### 보고서 읽는 법

| 상태 | 뜻 | 다음 확인 |
| --- | --- | --- |
| `ok` | 필수 정보 수집 완료 | 커널 버전과 원장 ID 대조 |
| `unreachable` | 호스트에 연결하지 못함 | 연결 경로와 정비 일정 |
| `failed` | 수집 모듈 실행 실패 | 실행 로그와 대상의 Python 경로 |
| `incomplete` | 필수 항목 중 일부 누락 | 배포판, 버전, 커널, 아키텍처 필드 |

플레이북은 보고서를 저장한 뒤 필수 항목을 검사한다. 마지막 검사에서 실패해도 먼저 보고서의 상태를 확인한다. 인벤토리에서 빠져 행 자체가 없는 서버는 [원장과 대조](scenarios/collection.md)해야 찾을 수 있다.

## 조회와 변경을 설계할 때

**조회는 얼마나 빨리 읽을 수 있는지, 패치는 몇 대가 동시에 빠져도 되는지부터 계산한다.** 예를 들어 웹 서버 12대 중 10대가 필요하고 이미 한 대가 비정상이면, 지금 트래픽에서 더 뺄 수 있는 서버는 한 대다. 클러스터에서는 이 계산에 쿼럼과 복제 상태를, 여러 가용 영역을 쓰면 영역별 여유 용량을 함께 반영한다. [배포판별 설치·패치 및 복구 절차](maintenance.md)

| Ansible 설정 | 제어하는 범위 | 적용 예 |
|---|---|---|
| `forks` / `-f` | 작업 하나에서 동시에 사용하는 워커 수. 기본값은 5 | 읽기 전용 수집을 20개 워커에서 시험한 뒤 접속 실패율과 소요 시간 비교 |
| `serial` | 한 묶음이 플레이 전체를 마칠 때까지 다음 묶음의 시작을 대기 | 한 대씩 트래픽 제외 → 설치 → 재부팅 → 서비스 복귀 확인 |
| `throttle` | 특정 태스크·블록에 할당할 워커 수. 상한은 forks와 serial의 제약을 따름 | 패키지 저장소 부하가 큰 다운로드 태스크만 4대씩 실행 |

호스트당 수집에 평균 4초가 걸리면 워커 20개로 2,000대를 읽는 단순 추산은 400초다. 실제 정비 창을 정할 때는 대표 서버 50~100대에서 SSH 연결 지연, 타임아웃, 보고서 작성 시간과 제어 노드 메모리를 측정한다. 동시에 시작한 작업은 각각의 병렬 한도를 사용하므로, 같은 서비스나 저장소를 공유하는 작업은 동시 실행 수도 함께 관리한다. [Ansible 실행 전략과 배치](https://docs.ansible.com/projects/ansible/latest/playbooks_strategies.html)

사설망 전체에 접근할 수 있는 제어 노드가 있고 정해진 시간 안에 끝난다면 CLI와 예약 작업으로 시작할 수 있다. 망·계정이 나뉘고 팀별 권한·승인·이력이 필요하면 Ansible Automation Platform의 인스턴스 그룹에 망별 실행 노드를 배치한다. 독립적인 조회는 job slicing으로 분산할 수 있다. 패치 작업을 슬라이스로 나누면 슬라이스마다 배치가 동시에 진행될 수 있으므로, 서비스 전체의 순서와 쿼럼을 지켜야 할 때는 한 워크플로에서 배치를 제어한다. [Red Hat Automation Controller 실행·용량 관리](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.5/html-single/using_automation_execution/index)

## 패치를 마쳤다고 보고하는 기준

NIST SP 800-40 Rev. 4는 패치 관리 과정을 식별, 우선순위 결정, 획득, 설치, 설치 검증으로 설명한다. 이를 운영 기록에 적용하면 다음 담당자가 어떤 서버에 무엇을 적용했고 어느 서버를 다시 봐야 하는지 확인할 수 있다. [NIST 기업 패치 관리 지침](https://csrc.nist.gov/pubs/sp/800/40/r4/final)

| 시점 | 변경 기록에 남길 내용 |
|---|---|
| 대상 선정 | 원장 기준 시각과 대상 ID, 서비스 소유 팀, 현재 버전, 해당 보안 공지와 처리 기한 |
| 시험·승인 | 승인한 저장소 릴리스와 목표 패키지·커널 버전, 대표 서버 시험 결과, 서비스별 중단 조건 |
| 배포 | 변경 번호, 플레이북과 실행 환경 버전, 실제 처리한 ID, 배치별 설치·재부팅 결과 |
| 종료·인계 | 실제 실행 커널과 업무 요청 결과, 승인 대상 수와 일치하는 성공·실패·연기 대수, 예외별 담당자와 다음 작업 창 |

단일 EC2에서 시작할 때는 개발 서버 한 대로 인벤토리와 SSH를 확인한 뒤 패키지 조회부터 실행한다. [패키지 조회와 설치 예시](maintenance.md#패키지-조회와-설치)

---

[EC2 태그로 대상 고르기](../terraform-test-1/docs/ansible-inventory.md) · [서버 2,000대 모니터링 설계](../../observability/monitoring-test-1/docs/fleet-architecture.md) · [실습 출처](../../../SOURCES.md#추가로-통합한-실습)
