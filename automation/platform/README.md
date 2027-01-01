[← Automation](../README.md)

# AWS 기반 구성과 팀별 변경 관리

네트워크를 여러 팀이 공유하면 같은 변경을 모든 팀의 상태 파일에 선언할 수 없습니다. 한 곳에서 생성하고 소비자는 필요한 식별자만 참조하도록 경계를 정합니다. 다음 두 자료는 각각 자원 간 의존성과 조직의 권한 경계를 설명하는 독립된 예제입니다.

| 관점 | 자료 | 설계 판단 |
| --- | --- | --- |
| 구성 | [AWS 모듈](aws/README.md) · [기반 계정](aws/ops/landing-zone/envs/foundation/README.md) | 상태 저장소와 네트워크를 어느 단계에서 제공할지 |
| 소유권 | [팀별 저장소](teams/README.md) · [계정 정책](teams/governance-template/README.md) | 조직 정책과 서비스 설정을 누가 승인할지 |
| 재사용 | [공통 라이브러리](teams/library-template/README.md) · [서비스 템플릿](teams/service-template/README.md) | 모듈 버전을 고정하고 환경별로 어떻게 승격할지 |

[HashiCorp의 모듈 조합 지침](https://developer.hashicorp.com/terraform/language/modules/develop/composition)처럼 이미 만들어진 네트워크를 입력으로 넘기면 서비스 모듈이 네트워크 생명주기를 떠맡지 않습니다. 반면 제공자가 서브넷을 교체하면 같은 ID를 읽는 모든 소비자를 찾아 변경 순서를 맞춰야 합니다.

명령은 별도 지시가 없으면 각 예제의 README가 있는 폴더를 기준으로 읽습니다. 로컬 경로가 바뀌어도 예시의 백엔드 키와 프로젝트 식별자는 자동으로 바뀌지 않습니다. 외부 저장소 생성, 정책 연결, 클라우드 적용은 각각 별도의 변경 작업입니다.
