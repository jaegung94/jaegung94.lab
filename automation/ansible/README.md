[← Automation](../README.md)

# Ansible 대상 선정과 서버 운영

플레이북에서 실패가 0건이어도 대상 원장에서 서버 한 대가 빠졌다면 작업은 미완료입니다. 어떤 서버를 관리해야 하는지는 원장에, 이번에 선택한 서버는 인벤토리에, 실제로 응답한 서버는 보고서에 남깁니다. 세 목록을 인스턴스 ID로 대조하면 발견 실패와 접속 실패를 구분할 수 있습니다.

| 단계 | 문서 | 검토할 내용 |
| --- | --- | --- |
| 대상 선택 | [인벤토리와 플레이북](inventory/README.md) · [EC2 태그 기준](../platform/teams/docs/ansible-inventory.md) | 환경 경계, 제외 대상, 대상 수와 ID |
| 실행 단위 | [역할 예시](inventory/docs/02-examples/custom-nginx/README.md) · [자산 수집](fleet/README.md) | 읽기 작업과 변경 작업에 필요한 권한 |
| 결과 대조 | [누락과 재시도](fleet/collection.md) · [수집 시나리오](fleet/scenarios/collection.md) | 미발견, 접속 불가, 불완전한 보고서 |
| 변경 | [패치와 복귀](fleet/maintenance.md) | 재부팅 뒤 응답 확인, 다음 배치를 중단할 기준 |

[실행 전략](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html)에서 `serial`은 한 배치의 범위를, `forks`는 작업을 수행할 워커 수를 제어합니다. 워커 수만 제한하면 서비스별 가용 용량을 지키기 어렵습니다. 배치가 끝날 때 정상 타깃 수와 실제 요청 결과를 확인합니다.

`inventory/`와 `fleet/`는 별개 작업 폴더입니다. 인벤토리 예시의 프로젝트 태그는 기존 값을 유지했습니다. 접속 정보와 실행 범위는 각 환경에서 확인해야 합니다.
