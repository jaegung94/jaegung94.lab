[jaegung94.lab](../../../README.md) / [프로젝트 탐방](../README.md)

# Claude와 만든 시세 알림 플랫폼

> **첫 질문**　[시세 API가 살아 있는데 데이터베이스 연결이 끊기면 어느 상태 검사가 실패할까?](apps/crypto-price-api/internal/handler/handler.go)

시세 한 건이 알림이 되기까지의 과정을 추적합니다. 로컬에서는 Go와 Python 서비스가 PostgreSQL을 공유합니다. AWS 설계에서는 서비스와 모니터링을 서로 다른 계정에 배치합니다.

[로컬에서 확인하기](#로컬에서-확인하기) · [AWS 구성](#aws-구성) · [설계 결정](docs/decisions/INDEX.md) · [Claude 협업 기록](docs/ai-workflow.md)

## 가격 한 건 따라가기

1. **수집**　[Go 수집기](apps/crypto-price-api/internal/handler/handler.go)가 외부 시세를 읽고 [PostgreSQL 저장소](apps/crypto-price-api/internal/repository/postgres.go)에 기록합니다.
2. **조회**　[API 라우터](apps/crypto-price-api/cmd/server/main.go)의 `GET /api/v1/prices`가 최신 가격 목록을 반환합니다.
3. **판단**　[Python 평가기](apps/crypto-alert-service/app/services/alert_evaluator.py)가 활성 알림에 필요한 종목을 골라 가격과 임계값을 비교합니다. 같은 조건이 연이어 충족되면 마지막 발동 시각과 대기 시간을 확인합니다.
4. **발송**　[알림 전송 코드](apps/crypto-alert-service/app/services/notifier.py)와 [메트릭 정의](apps/crypto-alert-service/app/metrics/custom_metrics.py)를 비교해 보세요. 전송 오류를 로그에 남긴 뒤에도 평가기가 발동 횟수를 올릴 수 있어, 실제 수신 여부는 전송 로그와 함께 확인해야 합니다.

## 로컬에서 확인하기

Docker Compose, OpenSSL과 curl이 필요합니다. 저장소 최상단에서 시작하세요. 최초 실행 시 이미지와 패키지를 내려받고, 가격 수집에는 외부 시세 API 연결이 필요합니다.

```bash
cd labs/projects/claude-driven-platform
test -e .env || (umask 077 && printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 16)" > .env)
docker compose up -d --build
docker compose ps
```

비밀번호는 이 폴더의 `.env`에 한 번 저장합니다. 파일이 이미 있으면 `POSTGRES_PASSWORD` 값이 있는지 확인하세요. 두 서비스가 실행된 뒤 아래 응답을 비교합니다.

```bash
curl -i http://localhost:8080/health
curl -i http://localhost:8080/ready
curl -s http://localhost:8080/api/v1/prices
curl -s http://localhost:8000/api/v1/alerts
```

- **상태 검사**　`/health`는 프로세스 응답을, `/ready`는 DB 연결까지 확인합니다. [Helm 배포 설정](apps/crypto-price-api/helm/templates/deployment.yaml)에서도 두 경로를 구분합니다.
- **데이터 확인**　가격이 비어 있으면 `docker compose logs crypto-price-api`에서 첫 수집 결과를 확인하세요. 알림 목록은 [조건 등록](apps/crypto-alert-service/app/api/routes.py) 전에는 비어 있습니다.
- **관측**　[Go 메트릭](http://localhost:9091/metrics)과 [Python 메트릭](http://localhost:8000/metrics)에서 각 서비스가 기록하는 값을 비교하세요.

실습이 끝나면 `docker compose down`으로 컨테이너를 중지합니다. PostgreSQL 볼륨은 다음 실습을 위해 남습니다. [Compose 설정](docker-compose.yml)

## AWS 구성

| 영역 | 확인할 코드 | 설계 질문 |
| --- | --- | --- |
| 공통 계정 | [Landing Zone](infra/terraform/landing-zone/) | 조직 정책과 GitHub 인증은 어디서 관리할까? |
| 서비스 계정 | [EKS와 RDS](infra/terraform/service/) | 서비스가 사용하는 네트워크와 데이터는 어디에 둘까? |
| 운영 계정 | [모니터링 인프라](infra/terraform/operations/) | 서비스 장애 때도 모니터링을 유지하려면? |
| 관측 도구 | [알림 규칙과 대시보드](monitoring/README.md) | 어떤 메트릭이 실제 알림으로 이어질까? |

[원본 개발 기록](docs/history.md)은 로컬 검증 과정과 수정 이력을 담고 있습니다. 실제 AWS 배포와 ECR 게시에는 별도 검증이 필요합니다. [GitHub Actions 예제](.github/workflows/)는 원본 프로젝트 루트를 기준으로 작성했습니다. 이 모음에서는 하위 폴더에 있으며, 배포 전에 계정·역할·`github_repo`를 대상 환경에 맞게 지정해야 합니다.

[원본 작업 가이드](assistant-guide.md) · [다섯 서비스의 VPC 설계와 비교하기](../cloud-portfolio/README.md) · [수집 노드 점검하기](../crypto-domain/README.md)

## License

MIT
