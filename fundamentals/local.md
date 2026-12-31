[jaegung94.lab](../README.md) / [Fundamentals](README.md)

# 로컬 실습

이 페이지의 명령은 저장소 최상단에서 실행합니다. Python 3.11 이상을 권장합니다. AWS 계정이나 컨테이너 환경은 필요하지 않습니다.

[서비스 목록](#서비스-목록) · [점검 서버 제외](#점검-서버-제외) · [서버 자산 수집](#서버-자산-수집) · [결제 장애](#결제-장애)

## 서비스 목록

[서비스 이름 목록](python-practice/ops/examples/03_collections.py)에서 중복을 제거한 결과와 이름별 개수를 비교합니다.

```sh
python3 -B fundamentals/python-practice/ops/examples/03_collections.py
```

```text
['ansible', 'nginx', 'terraform']
{'nginx': 2, 'terraform': 1, 'ansible': 1}
```

첫 줄에는 서비스 종류가, 둘째 줄에는 각 서비스의 등장 횟수가 표시됩니다. 입력에 `nginx`를 한 번 더 넣으면 둘째 줄의 `nginx` 값만 3으로 바뀝니다.

[Python 자료구조](python-practice/docs/02-language/05_collections.md)

## 점검 서버 제외

서버 세 대 중 한 대를 타깃 목록에서 뺍니다. 남은 서버가 두 가용 영역에 걸쳐 있을 때만 통과합니다. Terraform 1.11 이상으로 [선택 규칙](../automation/terraform/modules/target-selection/tests/selection.tftest.hcl)을 확인합니다.

```sh
terraform -chdir=automation/terraform/modules/target-selection test
```

예상 결과는 `6 passed, 0 failed`입니다. [공통 모듈과 서비스별 모듈](../automation/terraform/README.md)에서 이 규칙을 보안 그룹 연결과 어떻게 분리했는지 확인할 수 있습니다.

## 서버 자산 수집

수집 결과에 실패 기록이 없어도 원장에 등록된 서버가 보고서에서 빠질 수 있습니다. 원장의 서버 ID에서 수집에 성공한 ID를 빼면 누락과 실패를 모두 찾을 수 있습니다.

| 결과 | 확인할 항목 |
| --- | --- |
| 보고서에 서버가 없음 | 자산 원장, EC2 태그, 인벤토리 필터 |
| 접속 실패 | 정비 일정과 접속 로그 |
| 모듈 실행 실패 | 대상 서버의 Python 경로 |

[수집 보고서 해석 사례](../automation/ansible-test-1/scenarios/collection.md) · [Ansible로 로컬 보고서 만들기](../automation/ansible-test-1/README.md#로컬-수집-실습)

## 결제 장애

정상 결제와 실패한 결제를 한 번씩 보내고, 같은 요청에서 나온 응답과 로그, 트레이스를 비교합니다.

```sh
python3 -B -m unittest discover -s observability/monitoring-test-1/demo -v
```

[두 테스트](../observability/monitoring-test-1/demo/test_demo.py)가 통과하면 마지막에 `OK`가 표시됩니다. 테스트에 포함된 HTTP 503은 의도한 결과입니다.

1. **메트릭** · 정상 요청과 실패 요청이 각각 `2xx`, `5xx`로 집계됩니다.
2. **로그** · 실패 응답의 `trace_id`로 `payment_timeout`을 찾습니다.
3. **트레이스** · 같은 ID의 `GET /checkout`에서 하위 작업 `payment.authorize`가 시간 초과로 끝납니다.

[데모 서버 코드](../observability/monitoring-test-1/demo/server.py) · [Docker Compose로 알림과 복구 확인](../observability/monitoring-test-1/README.md#첫-장애를-재현하기)

## 기술별 자료

[클라우드](../infrastructure/cloud/README.md) · [컨테이너와 배포](../infrastructure/containers/README.md) · [네트워크와 서버](../infrastructure/networking/README.md) · [데이터와 메시징](../infrastructure/data/README.md) · [CI/CD](devops-basic/README.md)

## 외부 환경에서 실행할 때

- 개별 실습의 명령은 해당 안내서에 적힌 폴더에서 실행합니다.
- `REPLACE_ME`, `CHANGE_ME` 등의 예시 값은 로컬에서 설정합니다. 인증 정보와 Terraform 상태 파일은 커밋하지 않습니다.
- 배포, 삭제, 원격 설치는 비용이나 서비스 중단을 유발할 수 있습니다. 대상 계정과 호스트를 확인하고 독립된 실습 환경을 사용합니다.
