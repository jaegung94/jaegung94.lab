![jaegung94.lab - 스토리지와 데이터 흐름](.github/images/jaegung94-silver.gif)

# jaegung94.lab

서비스를 설계하고 변경한 뒤 그 결과를 검증하는 과정에서 참고할 기술 문서와 실습입니다. 원리를 공부할 때는 Fundamentals에서, 작업 중에는 아래 질문과 가장 가까운 분야에서 시작하세요.

| 분야 | 핵심 질문 | 바로 가기 |
| --- | --- | --- |
| [Fundamentals](fundamentals/README.md) | 병목과 장애가 생기는 원리는 무엇인가? | [동시성](fundamentals/05-database/README.md) · [용량과 복구](fundamentals/10-system-design/README.md) |
| [Infrastructure](infrastructure/README.md) | 어디에 배치하고 어떤 장애를 견딜 것인가? | [설계](infrastructure/architecture/README.md) · [운영](infrastructure/operations/README.md) |
| [Automation](automation/README.md) | 무엇을 변경하며 실패하면 어디서 멈추는가? | [Terraform](automation/terraform/README.md) · [Ansible](automation/ansible/README.md) |
| [Observability](observability/README.md) | 고객 영향과 수집 공백을 어떻게 구분하는가? | [수집 설계](observability/01-architecture/README.md) · [당직 대응](observability/07-operations/README.md) |
| [AI Tools](ai-tools/README.md) | 분석 결과를 코드와 기록으로 검증할 수 있는가? | [가설 검토](ai-tools/chatgpt/README.md) · [비교 기준](ai-tools/evaluation/README.md) |

## 작업을 따라 읽기

- **서비스 증설** — [대기열과 처리량](fundamentals/10-system-design/README.md)에서 포화 지점을 찾고 [컨테이너 확장](infrastructure/containers/README.md#자동-확장)과 [메트릭 용량](observability/03-metrics/README.md)을 함께 검토합니다.
- **서버 패치** — [자산 원장 대조](automation/ansible/fleet/collection.md), [트래픽 분리](automation/terraform/operations.md), [패치와 재부팅](automation/ansible/fleet/maintenance.md), [복구 판정](observability/07-operations/README.md) 순으로 봅니다.

## 자료의 적용 범위

분야별 README에서 개념, 구성 예시와 실습으로 이동합니다. 문서가 지정하는 버전은 해당 설명의 기준입니다. 실제 프로젝트는 각 실행 폴더의 버전 제약, 잠금 파일과 배포 설정을 함께 확인하세요. 산정 예시와 가상 장애에는 측정 환경이나 운영 실적이 전제되지 않습니다.

문서 열람에는 설치가 필요 없습니다. 명령 예시는 로컬 파일 생성부터 외부 계정 변경까지 영향이 다릅니다. 실행 위치와 대상 환경, 필요한 권한, 비용과 복구 절차를 먼저 확인하세요. 각 실습의 원본과 [제3자 자료 고지](infrastructure/containers/THIRD_PARTY_NOTICES.md)는 해당 폴더에 둡니다.
