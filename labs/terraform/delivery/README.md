[Terraform 실습](../README.md) · [변경 심사](../change-management/README.md) · [운영자 런북](RUNBOOK.md) · [플랫폼팀 최초 설정](SETUP.md)

# AWS 네트워크 변경을 승인 한 번으로 실행하기

세 번째 서브넷을 추가할 때 당직자가 터미널을 열고 AWS 프로필과 상태 키를 골라 명령을 복사하면, 검토한 계획과 다른 작업을 실행할 수 있다. 여기서는 변경할 값은 PR에, 배포 대상은 보호된 설정에 둔다. 당직자는 실행 요약에서 **어디에 무엇이 바뀌는지, 지금 시작해도 되는지**만 확인한다.

| 하고 싶은 일 | 한 번만 할 동작 | 어디까지 진행되나 |
| --- | --- | --- |
| Mac에서 지금 연습 | 로컬 복제본의 [rehearse.command](rehearse.command)를 더블 클릭 | 모의 시나리오 9개의 판단과 이유를 터미널에 표시 |
| GitHub에서 연습 | Actions → AWS 배포 리허설 (모의 데이터) → `main` → **Run workflow** | [리허설](../../../.github/workflows/egress-rehearsal.yml)이 같은 결과표와 회귀 검사 결과를 표시 |
| 별도 실습 계정에 배포 | PR 병합 뒤 [승인 화면](RUNBOOK.md)에서 **Approve and deploy** | 검토한 계획을 적용하고 AWS 구성과 남은 차이를 확인 |

GitHub 리허설은 [워크플로가 기본 브랜치에 올라간 뒤](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) 쓰기 권한이 있는 사람이 실행할 수 있다. 공개 Lab에 추가하는 워크플로는 수동 리허설 하나다. AWS 자격증명, OIDC, Terraform, 상태 저장소를 사용하지 않는다. 실제 배포는 [비공개 저장소용 예시](egress.yml.example)이며 최초 설정 전에는 작동하지 않는다.

## 먼저 첫 제안이 왜 탈락하는지 본다

[기존 입력](../change-management/inputs/current.tfvars.json.example)의 green은 슬롯 20이다. [첫 변경안](../change-management/inputs/proposal.tfvars.json.example)은 amber를 늘리면서 green도 21로 바꾼다. [리허설 코드](rehearse.py)는 원래 입력에 amber만 더한 수정안을 별도로 만들어 두 안을 [같은 검사 함수](policy.py)로 비교한다. 가상 계정과 축약한 계획을 사용한다. 정상 경로와 각 실패 분기는 독립된 상황이다.

Python 3.10 이상이 있는 환경에서는 저장소 루트에서 다음 한 줄로도 실행할 수 있다.

```sh
python3 -B labs/terraform/delivery/rehearse.py
```

리허설에서 출력하는 Markdown 표의 일부다. 차단해야 하는 입력이 통과하면 리허설 자체가 실패한다. Mac의 기본 연결 프로그램과 터미널의 한글 표시 폭에 따라 화면이 다를 수 있다.

```text
| 첫 제안 | 차단 | 기존 주소 또는 영역 변경 |
| 수정안 | 승인 대기 | blue·green 유지, amber 3건 생성, 게이트웨이 1건 수정 |
| 시작자가 직접 승인 | 차단 | 승인 권한 또는 역할 분리 위반 |
| 당직자 승인 | 적용 가능 | 대상과 승인 원본 일치, 유효 시간 이내 |
```

[회귀 검사](test_delivery.py)는 계획 교체, 재검사 중 만료, 잘못된 역할, 경로 누락, 적용 실패도 주입한다. 저장 계획 한 건만 사용하고 실패 시 재시도하지 않는지 검사한다. AWS와 외부 명령은 모의 응답으로 대체한다.

```sh
python3 -B -m unittest discover -s labs/terraform/delivery -v
```

[unittest](https://docs.python.org/3/library/unittest.html#command-line-interface) 출력에서 각 검사 이름 뒤의 `ok`와 마지막 `OK`를 확인한다. 검사 수와 소요 시간은 버전과 환경에 따라 달라진다.

## 실제 계정에서 사람이 하는 일

1. **서비스팀**이 [zones.json](zones.json)을 PR로 바꾼다. 현재는 blue와 green 두 영역이다. 첫 배포가 확인된 다음에만 아래 amber 항목을 같은 객체에 추가한다. 기존 키는 유지한다.
2. **네트워크 검토자**가 대역·역할·버킷·경로와 코드 차이를 확인한다. 승인된 변경이 보호된 `main`에 병합되면 계획 작업이 자동으로 시작된다.
3. **운영 당직자**가 승인하거나 보류한다. 바뀔 것이 없으면 승인 요청이 생기지 않는다. 적용 작업은 계정 선택, 원본 대조, 적용, 재계획과 AWS 재조회를 담당한다.

```json
{
  "amber": { "az": "ap-northeast-2b", "slot": 30, "steady_ips": 70, "surge_ips": 20, "reserve_ips": 10 }
}
```

이 실습에서는 서울 리전 전용 VPC의 **네트워크 구성 확인**까지 자동화한다. 애플리케이션 배포, 트래픽 전환, 실제 파일 읽기, 운영망 변경과 자원 철거는 포함하지 않는다. [실행기](deploy.py)에는 로컬 운영자용 배포 명령이나 삭제 옵션이 없다.

[다음 · 승인 화면과 실패 시 행동](RUNBOOK.md) · [변경 권한을 나누는 이유](../../../02-devops-sre-platform/03-infrastructure-as-code/CHANGE-MANAGEMENT.md)
