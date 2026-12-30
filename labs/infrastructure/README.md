[jaegung94.lab](../../README.md)

# Infrastructure

**AWS × Terraform**　[아키텍처 설계](../projects/cloud-portfolio/README.md) · [아키텍처 구축](../projects/cloud-portfolio/BUILD.md)

| 분야 | 주요 작업 |
| --- | --- |
| [클라우드](../cloud/README.md) | 계정 분리, 주소 할당, 컴퓨팅 자원 점검 |
| [컨테이너와 배포](../containers/README.md) | 이미지 빌드, 배포 정책, 자동 확장 |
| [네트워크와 서버](../networking/README.md) | 요청 분산, 프록시 설정, 서비스 간 통신 |
| [데이터와 메시징](../data/README.md) | 상태 복구, 캐시, 메시지 처리, 검색 |

## 시세 API 배포 점검

요청이 Service를 거쳐 올바른 Pod와 포트에 도착하는지 확인합니다. 시세 조회와 메트릭 수집에는 서로 다른 포트를 씁니다.

| 확인할 파일 | 점검 항목 |
| --- | --- |
| [기본 설정](../projects/claude-driven-platform/apps/crypto-price-api/helm/values.yaml) | 서비스 포트와 애플리케이션의 `PORT`가 모두 `8080`인지 확인합니다. 메트릭 포트는 `9090`입니다. |
| [Service](../projects/claude-driven-platform/apps/crypto-price-api/helm/templates/service.yaml) | `selector.app`이 Pod의 `app` 레이블과 일치해야 합니다. |
| [Deployment](../projects/claude-driven-platform/apps/crypto-price-api/helm/templates/deployment.yaml) | `targetPort`에 지정한 `http`와 `metrics`가 컨테이너의 포트 이름과 일치해야 합니다. |

포트와 레이블이 일치해도 데이터베이스 연결이 끊기면 준비 상태 검사가 실패합니다. [상태 검사 코드 리뷰](../ai-tools/README.md#코드-리뷰-예제)에서 해당 조건을 확인합니다.

[시세 API 실행 방법](../projects/claude-driven-platform/README.md#로컬에서-확인하기) · [배포 자동화](../automation/README.md)
