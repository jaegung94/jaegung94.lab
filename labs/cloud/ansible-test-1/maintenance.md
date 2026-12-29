[jaegung94.lab](../../../README.md) / [Automation](../../automation/README.md) / [Ansible 서버 운영](README.md)

# 설치·조회와 롤링 패치 절차

패키지 배포 시 대상과 재시도 범위를 정하는 예는 [서비스 단위 설치 사례](scenarios/package-rollout.md)에, 재부팅 뒤 업무 요청이 실패했을 때의 판단은 [커널 패치 사례](scenarios/kernel-patch.md)에 담았다.

## 패키지 조회와 설치

SSH로 접속할 수 있는 AL2023 개발 서버 한 대를 지정한다. 아래 호스트 이름을 실제 개발 서버 주소로 바꾸고 해당 계정의 인증을 준비한다. 인벤토리의 끝에 붙인 쉼표는 호스트 목록을 직접 전달한다는 뜻이다. `ping`은 SSH·인증·원격 Python 경로를 점검한다. RPM 조회는 원격 패키지 DB에서 읽으며, 패키지가 없으면 `rpm -q`가 비정상 종료하므로 출력에서 미설치와 접속 오류를 구분한다.

```bash
inventory='dev-web.example.org,'
scope=all
ansible -i "$inventory" "$scope" --list-hosts
ansible -i "$inventory" "$scope" -u ec2-user -m ansible.builtin.ping
ansible -i "$inventory" "$scope" -u ec2-user -m ansible.builtin.command -a 'rpm -q nginx'
ansible -i "$inventory" "$scope" -u ec2-user -m ansible.builtin.command -a 'systemctl is-active nginx'
```

개발 서버 한 대에 공통 도구를 설치할 때는 DNF 모듈로 원하는 상태를 선언한다. 아래 명령은 `jq` 설치 여부를 점검하고 변경 예상 결과를 확인한 뒤 적용한다. 실제 운영에서는 시험 → 대표 호스트 → 서비스별 배치 순으로 진행하고, 각 배치 뒤에 버전 조회와 서비스 점검을 수행한다. [Ansible check mode와 지원 범위](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)

```bash
ansible -i "$inventory" "$scope" -u ec2-user -b -m ansible.builtin.dnf -a 'name=jq state=present' --check
ansible -i "$inventory" "$scope" -u ec2-user -b -m ansible.builtin.dnf -a 'name=jq state=present'
ansible -i "$inventory" "$scope" -u ec2-user -m ansible.builtin.command -a 'rpm -q jq'
```

같은 입력으로 다시 실행하면 이미 충족된 설치 태스크는 `ok`가 되어야 한다. 버전 준수가 목적이면 버전이 포함된 패키지 식별자를 선언하고 설치 결과와 비교한다. 설정 파일은 `template`과 구문 검사, 변경 시에만 작동하는 핸들러를 조합한다. 예를 들어 Nginx는 설정 변경 뒤 `nginx -t`로 구문을 확인하고 서비스의 `/healthz` 응답을 점검한다.

## OS와 커널 패치

**변경 단위는 ‘같은 업데이트를 받아도 되는 서버’와 ‘같이 내려가도 되는 서버’의 교집합이다.** OS·아키텍처·커널 계열별로 패키지를 선정한 뒤 서비스·AZ·클러스터별로 배치를 나눈다. 웹 서버가 12대이고 피크 때 10대가 필요하면 여유는 2대다. 이미 한 대가 비정상이면 이번 배치에는 최대 한 대만 넣는다. 3노드 쿼럼 클러스터는 한 노드 복귀와 복제 동기화를 확인한 뒤 다음 노드로 넘어간다. 단독 서버는 서비스 중단 창이나 대체 인스턴스를 먼저 확보한다.

### 배포판별로 목표 버전 결정

| 대상 | 일반 패키지·OS 업데이트 | 커널 업데이트와 확인 |
|---|---|---|
| Amazon Linux 2023 | 시험한 저장소 릴리스를 변경 기록에 고정한다. 전체 릴리스 업데이트는 `ansible.builtin.dnf`의 `releasever`에 그 값을 넣고 `name: '*'`, `state: latest`로 실행한다. | 이 가이드의 예시는 6.1 계열 AMI를 사용한다. 같은 계열의 보안 업데이트인지 다른 커널 계열로 이전하는 변경인지 먼저 정하고 설치 대상으로 지정한다. 재부팅 후 승인한 전체 `uname -r` 문자열과 대조한다. [AWS 버전 고정 업데이트](https://docs.aws.amazon.com/linux/al2023/ug/updating.html) · [AWS 커널 계열별 절차](https://docs.aws.amazon.com/linux/al2023/ug/kernel-update.html) |
| RHEL 9 | 활성 저장소·보안 공지(RHSA)와 대상 패키지를 매핑한다. 보안 메타데이터가 있는 저장소에서 `dnf`의 `security: true`, `state: latest`로 보안 업데이트를 선별할 수 있다. 시험과 운영은 같은 저장소 스냅샷을 쓴다. | 목표 커널 패키지와 의존성을 설치하고 `grubby --default-kernel`로 다음 부팅 대상을 점검한다. 이전 정상 커널을 남기고 재부팅 후 실행 버전을 확인한다. [Ansible DNF](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/dnf_module.html) · [RHEL 9 커널 운영 지침](https://docs.redhat.com/en-us/documentation/red_hat_enterprise_linux/9/pdf/managing_monitoring_and_updating_the_kernel/Red_Hat_Enterprise_Linux-9-Managing_monitoring_and_updating_the_kernel-en-US.pdf) |
| Ubuntu LTS | 보안 공지(USN)의 수정 패키지와 대상 릴리스를 확인한다. 승인된 저장소에서 `ansible.builtin.apt`로 `패키지명=버전`을 설치한다. 자동 업데이트 타이머·APT 잠금·서비스 자동 재시작 시간을 정비 창과 조율한다. | generic·AWS·HWE 등 기존 커널 계열에 맞는 이미지와 메타패키지를 확인한다. `/var/run/reboot-required`는 재부팅 판단 자료이며 최종 판정에는 실행 커널을 쓴다. Livepatch 사용 시에도 새 커널로 전환하려면 재부팅이 필요하다. [Ansible APT](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/apt_module.html) · [Ubuntu 자동 업데이트](https://ubuntu.com/server/docs/how-to/software/automatic-updates/) · [Livepatch와 재부팅](https://ubuntu.com/security/livepatch/docs/client/explanation/troubleshooting/do-i-need-to-reboot/) |

### 정비 창에서 실행하는 순서

1. **사전 점검.** 대상 ID·현재 커널·목표 커널·패키지 버전·작업 기한을 기록한다. 루트와 `/boot` 여유 공간, 패키지 잠금, 저장소 접근·서명, 필수 드라이버, 백업과 콘솔 복구 경로를 확인한다. 서비스 담당자는 변경 전 오류율·지연·정상 백엔드 수를 기록한다.
2. **대표 서버 시험.** 같은 이미지·아키텍처·서비스 역할을 대표하는 시험 서버에 실제 설치와 재부팅을 수행한다. 운영에서는 대표 호스트 한 대를 정해 트래픽을 빼고 기존 연결이나 실행 중인 배치 작업이 끝나기를 기다린다. 패키지가 서비스를 재시작할 수 있으므로 드레인은 설치보다 먼저 수행한다.
3. **설치와 재부팅.** 승인된 패키지를 설치하고 설치 DB와 다음 부팅 항목이 목표를 가리키는지 확인한다. 실행 커널이 목표와 다르면 `ansible.builtin.reboot`로 재부팅하고 원격 명령 실행이 복구될 때까지 기다린다. 이미 설치됐지만 아직 재부팅되지 않은 서버도 이 조건에 포함한다. 사용자 공간 패치만 했다면 영향받은 서비스의 재시작 요건을 따른다. [Ansible reboot](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/reboot_module.html)
4. **검증과 복귀.** 새로 읽은 `uname -r`와 목표 릴리스가 정확히 일치하는지 확인한다. 파일시스템 마운트, 핵심 서비스, 로컬 헬스체크를 점검한 뒤 부하분산기에 다시 등록한다. 외부 요청 성공률·지연 또는 클러스터 복제 상태가 기준 범위로 돌아오고 관찰 시간(예: 10분)이 지난 뒤 다음 배치를 연다.
5. **이상 시 중단과 복구.** 부팅 실패 한 대, 쿼럼 여유 부족, 서비스 오류율 임계치 초과 중 하나라도 발생하면 다음 배치를 멈춘다. 비정상 호스트는 트래픽에서 제외하고 콘솔로 이전 정상 커널을 선택해 부팅하거나 검증된 AMI로 교체한다. 데이터가 있는 서버는 서비스 소유자의 복원·동기화 절차를 따른다. 복구 후 업무 요청을 재검증하고 실패 원인과 재시도 대상 ID를 기록한다.
6. **완료 보고.** 승인 대상 수를 분모로 두고 목표 버전·서비스 복귀 확인, 설치 후 재부팅 대기, 실패, 연기로 나눈다. 각 예외에는 소유 팀과 다음 작업 창을 붙인다. 교체형 EC2는 시작 템플릿과 원본 이미지에도 수정을 반영해 다음 증설 때 취약 버전이 재등장하는 것을 막는다.

### 플레이북으로 옮길 때

운영 변경 플레이에는 `strategy: linear`, `serial: 1`(첫 실행 예시), `any_errors_fatal: true`를 지정한다. 서비스별 드레인·등록 API는 제어 노드에 위임하고 실제 트래픽 상태를 조회해 완료를 확인한다. 한 호스트가 실패하면 현재 배치에서 이미 시작한 작업은 진행될 수 있다. 다음 배치 진입을 막고 현재 배치의 모든 호스트 상태를 확인한다. 쿼럼·AZ별 동시 중단 수는 인벤토리 선정과 서비스 상태 검사에서 보장한다. [Ansible 배치 실행](https://docs.ansible.com/projects/ansible/latest/playbooks_strategies.html) · [드레인과 위임 예제](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_delegation.html)

아래는 **설치 및 다음 부팅 항목 검증을 마친 후** 사용하는 태스크 발췌다. `expected_kernel`에는 검증한 OS·아키텍처별 전체 커널 릴리스를 인벤토리 변수로 전달한다. 마지막 검증이 성공하면 서비스 점검 단계로 넘어간다.

```yaml
- name: 현재 실행 커널 읽기
  ansible.builtin.command: uname -r
  register: running_kernel
  changed_when: false

- name: 목표 커널로 전환
  ansible.builtin.reboot:
    reboot_timeout: 900
  become: true
  when: running_kernel.stdout != expected_kernel

- name: 실제 부팅된 커널 검증
  ansible.builtin.command: uname -r
  register: verified_kernel
  changed_when: false
  failed_when: verified_kernel.rc != 0 or verified_kernel.stdout != expected_kernel
```
