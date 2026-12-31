[← Automation](../../README.md) · [Terraform](../README.md)

# 공통 모듈 설계

**함께 바뀌는 기능을 한 모듈로 묶습니다.** 예를 들어 서버 점검 중에도 보안 그룹은 유지해야 합니다. 그래서 보안 그룹을 연결하는 기능과 요청을 받을 서버를 고르는 기능을 분리합니다.

## 입력과 출력

| 모듈 | 입력 | 출력 |
| --- | --- | --- |
| [보안 그룹 연결](server-access/README.md) | VPC, 출발지 보안 그룹, 포트, 서버별 네트워크 인터페이스 | 보안 그룹 ID와 연결 목록 |
| [타깃 선택](target-selection/README.md) | 서버별 ID와 가용 영역, 점검할 서버 이름 | 요청을 받을 서버 이름과 ID |
| [타깃 그룹 구성](http-targets/README.md) | VPC, 포트, 상태 검사 경로, 선택한 서버 | 타깃 그룹 ARN과 등록 목록 |

포트는 호출자가 전달합니다. 내부 API가 `8080`을 쓰고 다른 서비스가 `9000`을 써도 같은 모듈을 사용할 수 있습니다.

## 타깃 선택 모듈

1. [입력 검사](target-selection/variables.tf)에서 중복된 인스턴스 ID와 목록에 없는 점검 대상을 거릅니다.
2. [선택 규칙](target-selection/main.tf)에서 점검할 서버 한 대만 제외합니다.
3. [출력 검사](target-selection/outputs.tf)에서 남은 서버가 최소 두 가용 영역에 분산됐는지 확인합니다.

<details>
<summary>AWS 계정 없이 선택 규칙 테스트</summary>

저장소 최상단에서 실행합니다.

```sh
terraform -chdir=automation/terraform/modules/target-selection test
```

[테스트 6개](target-selection/tests/selection.tftest.hcl)는 전체 등록, 한 대 제외, 원상 복귀, 잘못된 이름, 가용 영역 부족, 중복 ID를 확인합니다. 실제 서버의 응답 상태와 여유 용량은 [점검 전에 따로 확인합니다](../operations.md#타깃-등록-해제와-재등록).

</details>

[서비스 모듈 설계](../services/README.md) · [AWS 공통 모듈 목록](../../terraform-test-1/modules/README.md) · [모듈 작성 가이드](../../terraform-practice/docs/01-guide/module-build-guide.md)
