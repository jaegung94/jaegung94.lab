[← jaegung94.lab](../README.md)

# Infrastructure

인프라를 검토할 때는 한 요청이 들어와 데이터가 기록되기까지 거치는 구성 요소와, 하나를 잃어도 남아야 하는 기능을 표시합니다. 그 그림에 필요한 자원과 복구 순서를 연결하면 구축 후에도 설계의 전제를 검증할 수 있습니다.

| 영역 | 문서 | 결정할 내용 |
| --- | --- | --- |
| 아키텍처 | [설계 방법](architecture/README.md) · [조직과 계정](architecture/enterprise.md) · [FinOps](architecture/finops.md) | 장애 경계, 소유 팀, 비용 배분 |
| 클라우드 | [AWS와 컴퓨팅](cloud/README.md) | 리전·계정·네트워크 배치 |
| 네트워크 | [요청 처리와 서비스 연결](networking/README.md) | 진입점, 라우팅, 접근 통제 |
| 실행 환경 | [컨테이너와 배포](containers/README.md) | 배포 중 여유 용량, 노드와 워크로드 확장 |
| 저장과 전달 | [데이터와 메시징](data/README.md) | 쓰기 확정, 복제 지연, 재처리 |
| 운영 | [운영 기준](operations/README.md) · [서비스 수준](operations/service-levels.md) · [이관과 업그레이드](operations/projects/README.md) | 사용자 영향, 전환 시점, 복구 가능성 |

## 설계에서 검증까지

[AWS Well-Architected](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)를 검토 기준으로 쓰되 리전과 서비스의 제약은 선택한 환경에서 확인합니다. [용량 계산의 전제](../fundamentals/10-system-design/README.md)를 기록하고 [구성 변경](../automation/platform/README.md)과 [관측 경로](../observability/01-architecture/README.md)를 연결하세요. 이관 사례의 장비와 장애는 연습 조건입니다. 실습별 Helm 차트, 공급자와 클러스터 버전은 각 설정에 따릅니다.
