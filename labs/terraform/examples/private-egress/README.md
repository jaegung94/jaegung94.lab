[Terraform 실습과 명령](../../README.md) · [조합](main.tf) · [입력](variables.tf) · [출력](outputs.tf) · [시험](tests/composition.tftest.hcl) · [공급자 버전](versions.tf)

# 서울 리전에서 세 번째 송신 경로 추가하기

이 루트는 [주소 계획 모듈](../../modules/subnet-plan/README.md)의 `subnets` 출력을 [AWS 경로 모듈](../../modules/aws-private-paths/README.md)에 넘긴다. `network`에는 기존 VPC ID·대역, 버킷 이름, 읽기 역할 ARN이 들어간다. `zones`는 영역별 슬롯과 주소 예산이다. 테스트 파일의 식별자는 모두 가상이며 실제 계정 정보를 채울 필요가 없다.

[모의 공급자](https://developer.hashicorp.com/terraform/language/tests/mocking)는 시험에서만 사용한다. 공급자 구성은 `ap-northeast-2`를 선택한다. 일반 실행에서는 실제 AWS 공급자를 쓰므로 이 실습의 확인 절차는 테스트 파일에 지정한 계획 단계까지다.

| 비교 항목 | two_paths | three_paths |
| --- | --- | --- |
| `subnets`의 키 | blue, green | amber, blue, green |
| blue의 CIDR | 10.42.10.0/24 | 10.42.10.0/24 |
| green의 CIDR | 10.42.20.0/24 | 10.42.20.0/24 |
| `spare_ips` | blue 11, green 0 | amber 151, blue 11, green 0 |
| `paths`에서 확인할 수 있는 키 수 | 2 | 3 |
| 코드가 선언한 AWS 자원 수 | 7 | 10 |

시험에서는 양쪽 키를 같은 집합 형식으로 바꿔 비교한다. [Terraform의 동등 비교](https://developer.hashicorp.com/terraform/language/expressions/operators)는 값과 형식을 함께 비교하므로, 키의 나열 순서나 모음의 형식보다 실제로 빠진 키를 찾는 데 집중할 수 있다.

계산은 키마다 서브넷·테이블·연결 세 개에 공통 엔드포인트 하나를 더한다. 각 `run`은 입력이 다른 계획을 비교한다. 위 표의 차이만 보고 이미 존재하는 환경에서 생성 3건으로 끝난다고 단정하지 않는다. 공통 엔드포인트의 테이블 목록도 달라지고 기존 상태에 따라 계획은 달라진다.

## 루트의 입력과 실행 범위 확정하기

| 구분 | 이 예제에서 확인할 파일 | 설계표에 남길 결정 |
| --- | --- | --- |
| 값의 출처 | [시험 입력](tests/composition.tftest.hcl)과 [배포용 영역 목록](../../delivery/zones.json) | 시험의 가상 값과 배포 실행기가 조합하는 환경 값을 분리한다. |
| 연결 | [main.tf](main.tf)와 [outputs.tf](outputs.tf) | `module.plan.headroom`은 루트의 `spare_ips`로, `module.plan.subnets`는 다음 모듈 입력과 루트 출력으로 이어진다. |
| 상태 | [배포 예시의 초기화](../../delivery/SETUP.md) | 두 자식 모듈이 같은 루트의 상태를 공유한다. 개발·운영을 추가할 때는 각각 대상 계정, 키와 쓰기 역할을 고정한다. |
| 승인 | [수정안의 계획 발췌](../../change-management/evidence/plan-fragment.json) | 선언 수의 차이와 별개로 기존 엔드포인트의 테이블 목록 갱신까지 승인 범위에 넣는다. |

[모듈 설계 실습의 상태 관리표](../../README.md#4-상태를-나누고-소유자를-정하기)와 [CI/CD 설계](../../README.md#5-cicd에서-검토한-변경만-통과시키기)로 돌아가 누락된 칸을 채운다.

검토를 마치면 이전 영역의 CIDR과 키가 유지됐다는 사실, 새 영역의 남은 주소 수, 미확정인 실제 ID와 도달성을 적는다. 다음으로 [인프라 변경 검토 방법](../../../../02-devops-sre-platform/03-infrastructure-as-code/MODULES.md)을 참고해 기존 환경에서만 검증할 수 있는 조건을 구분한다.

[다음 실습 · 기존 영역이 바뀐 PR을 찾아내고 운영 반영을 결정하기](../../change-management/README.md)
