[jaegung94.lab](../README.md) / 첫 실험

# 🧪 첫 실험 노트

[서비스 목록](#서비스-목록) · [공유 네트워크](#공유-네트워크) · [서버 자산 수집](#서버-자산-수집) · [결제 장애](#결제-장애)

어떤 도구도 설치하지 않고 시작하려면 [서버 자산 수집](#서버-자산-수집)을 골라 보세요. 나머지 세 실험은 **Python 3.11 이상**으로 저장소 최상단에서 실행할 수 있습니다.

## 서비스 목록

**목록에는 이름이 네 번 나오는데 서비스는 몇 종류일까요?**

[컬렉션 예제](foundations/python-practice/ops/examples/03_collections.py)의 입력은 `nginx`, `terraform`, `ansible`, `nginx`입니다. 두 함수 중 하나는 이름을 한 번씩만 보여 주고, 다른 하나는 등장 횟수를 셉니다.

```sh
python3 -B labs/foundations/python-practice/ops/examples/03_collections.py
```

<details>
<summary>출력 두 줄과 해설 보기</summary>

```text
['ansible', 'nginx', 'terraform']
{'nginx': 2, 'terraform': 1, 'ansible': 1}
```

첫 줄에서는 `set`으로 중복을 없애고 `sorted`로 정렬했습니다. 두 번째 줄에서는 이름을 딕셔너리의 키로 사용해 `nginx`가 두 번 등장했다는 정보도 남겼습니다.

`nginx`를 하나 더 넣어 보세요. 첫 줄은 그대로이고 두 번째 줄의 `nginx`만 3으로 바뀝니다.

</details>

다음 읽을거리 · [리스트와 집합, 딕셔너리의 쓰임](foundations/python-practice/docs/02-language/05_collections.md)

## 공유 네트워크

**결제 팀이 개발 환경의 VPC를 바꾸면 정산 팀도 확인해야 할까요?**

[계정 카탈로그](cloud/terraform-test-1/catalog/accounts.json)의 `services`에서 `01_PAYMENTS`와 `03_SETTLEMENT`의 `dev` 값을 찾아보세요. 이어서 `targets`에서 그 대상의 `network_owner`를 확인합니다.

```sh
python3 -B labs/cloud/terraform-test-1/scripts/catalog.py
```

<details>
<summary>검증 결과와 변경 범위 보기</summary>

```text
Verified 2 domains, 3 services, 6 targets and 6 AWS accounts
```

위 명령은 로컬 카탈로그의 연결 관계를 검사합니다. 두 서비스 모두 `payments-dev`를 가리키고, 네트워크는 `01_PAYMENTS`가 소유합니다.

결제 서비스 전용 이미지 저장소 설정만 바꾸면 결제 쪽만 검증합니다. 공유 VPC 설정을 바꾸면 그 VPC를 사용하는 정산의 개발 환경도 검증 대상에 들어갑니다. [변경 감지 코드](cloud/terraform-test-1/service-template/select-roots.py)에서 `shared_owners`에 항목을 추가하는 부분과 그 항목을 조회하는 부분을 비교해 보세요.

</details>

다음 읽을거리 · [서비스 300개의 저장소와 배포 권한 나누기](cloud/terraform-test-1/README.md)

## 서버 자산 수집

**서버 2,000대의 커널을 조사했습니다. 보고서에는 1,988행이 있는데 성공은 1,980건입니다. 몇 대를 다시 확인해야 할까요?**

[Ansible 수집 사례](cloud/ansible-test-1/scenarios/collection.md)에서 가져온 가상 상황입니다. 원장에 없는 서버와 중복 행은 없습니다. 보고서에 접속 실패가 7건, 모듈 실행 실패가 1건 기록됐습니다.

<details>
<summary>보고서에 없는 서버까지 계산해 보기</summary>

| 확인할 대상 | 대수 | 첫 조치 |
| --- | ---: | --- |
| 원장에는 있지만 보고서에 없는 서버 | 12 | EC2 태그와 인벤토리 필터 대조 |
| 접속 실패 | 7 | 정비 일정과 접속 로그 확인 |
| 모듈 실행 실패 | 1 | 호스트의 Python 경로 확인 |

**총 20대**입니다. 보고서에서 실패한 행만 찾으면 12대를 놓칩니다. 원장의 전체 ID에서 수집에 성공한 ID를 빼면 세 경우를 모두 찾을 수 있습니다.

정비 중인 2대를 제외하고 18대의 재수집에 성공하면 1,998대의 커널을 확인한 셈입니다. 남은 2대는 다음 확인 시각과 담당자를 기록합니다.

</details>

다음 실험 · [Linux 한 대에서 직접 보고서 만들기](cloud/ansible-test-1/README.md#로컬-수집-실습) · [커널 패치를 중단한 이유](cloud/ansible-test-1/scenarios/kernel-patch.md)

## 결제 장애

**결제 요청이 503을 반환했습니다. 로그 수백 줄 중 어떤 줄이 이 요청의 기록일까요?**

[데모 테스트](observability/monitoring-test-1/demo/test_demo.py)는 정상 결제와 실패하는 결제를 한 번씩 보냅니다. 응답에서 얻은 `trace_id`가 로그와 트레이스에도 들어 있는지 확인합니다.

```sh
python3 -B -m unittest discover -s labs/observability/monitoring-test-1/demo -v
```

<details>
<summary>테스트 결과와 실패한 호출 찾기</summary>

두 테스트가 통과하면 마지막에 `OK`가 나옵니다. 모의 결제 실패도 테스트가 의도한 결과입니다.

1. **메트릭**에서 성공한 요청 한 건과 실패한 요청 한 건이 각각 `2xx`, `5xx`로 집계됩니다.
2. **로그**에서 실패 응답과 같은 `trace_id`를 찾으면 오류 원인 `payment_timeout`을 볼 수 있습니다.
3. **트레이스**에서 같은 ID를 따라가면 `GET /checkout` 안의 결제 승인 작업 `payment.authorize`가 시간 초과로 끝난 것을 확인할 수 있습니다.

[데모 서버 코드](observability/monitoring-test-1/demo/server.py)에서 `payment_timeout`을 검색하면 각 기록을 만드는 위치가 보입니다.

</details>

다음 실험 · [Docker Compose로 장애를 재현하고 Grafana에서 실패한 요청 찾기](observability/monitoring-test-1/README.md#첫-장애를-재현하기)

---

[프로젝트 탐방](projects/README.md) · [주제별 서가로 돌아가기](../README.md#주제별-서가) · [실험 결과를 기록할 런북 양식](../shared/templates/runbook.md)
