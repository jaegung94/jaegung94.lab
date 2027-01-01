# 수집기 이중화와 S3 호환 스토리지 실험


이 예제는 `MINIO_ROOT_PASSWORD` 환경변수를 요구한다. 실습용 값은 로컬에서만 주입하고 URL에 안전한 문자를 사용한다.

체크아웃의 트레이스는 Nginx가 두 Alloy 수집기에 라운드로빈으로 분배하고, 두 수집기가 같은 Tempo로 전송한다. 로그는 기본 스택의 파일 수집기 한 개가 읽는다. Loki는 로그 청크와 인덱스를 MinIO의 `checkout-logs`에, Tempo는 완료된 블록을 `checkout-traces`에 기록한다. 각 백엔드의 WAL은 해당 컨테이너의 전용 볼륨에 있다.

## 시작

`observability/08-lab/`에서 실행한다. 기본 실험이 실행 중이면 먼저 `docker compose stop`으로 호스트 포트를 비운다. 이 구성은 독립된 Compose 프로젝트와 데이터 볼륨을 사용한다. 첫 빌드에는 Go 모듈 다운로드 및 MinIO 컴파일 시간이 필요하다.

```bash
dc() { docker compose -f compose.yaml -f deploy/object-store/compose.yaml "$@"; }
dc config --quiet
dc build minio
dc up -d
dc ps -a
dc --profile check run --rm smoke
```

`create-buckets`가 코드 0으로 종료되면 두 버킷이 준비된 상태다. `smoke`는 실제로 503을 한 건 발생시킨 뒤 메트릭 증가, 동일한 trace ID의 오류 로그, 결제 실패 span을 조회한다.

## 부하 분산과 장애 실험

정상 트래픽이 발생하는 동안 최근 게이트웨이 로그의 `upstream=`에 서로 다른 두 주소가 등장하는지 확인한다. 한 수집기를 멈춘 뒤 다시 검사해 남은 수집기만으로 새 트레이스가 조회되는지 확인한다.

```bash
dc logs --tail 20 trace-gateway
dc stop receiver-a
dc --profile check run --rm --no-deps smoke
dc logs --tail 20 trace-gateway
dc start receiver-a
```

연결 실패 직후에는 한 로그 행에 시도한 두 주소가 기록될 수 있다. 중단 순간 메모리 큐에 남은 span은 유실될 수 있다. 이 구성에서 Nginx, Tempo, Loki, MinIO는 각각 단일 인스턴스다.

## 객체 확인

기본 트래픽을 몇 분간 흘려 보낸 뒤 확인한다. 애플리케이션에서 바로 조회된 로그와 트레이스도 청크와 블록이 닫힌 뒤에 객체로 보인다. 업로드를 빨리 관찰하도록 실습용 청크·블록 생성 시간을 1분으로 설정했다. 로그 버킷에서는 `fake/` 아래 청크, 트레이스 버킷에서는 블록의 `meta.json`과 데이터 파일을 찾는다.

```bash
dc exec minio mc ls lab
dc exec minio mc ls --recursive lab/checkout-logs/fake/ | head
dc exec minio mc find lab/checkout-traces --name meta.json | head
dc down
```

MinIO는 로컬 실습용 소스 빌드로만 사용한다. 서버·클라이언트 버전과 Nginx의 동적 upstream 해석은 다음 자료에서 확인할 수 있다. [MinIO 서버 릴리스](https://github.com/minio/minio/releases/tag/RELEASE.2025-10-15T17-29-55Z) · [MinIO Client 릴리스](https://github.com/minio/mc/releases/tag/RELEASE.2025-08-13T08-35-41Z) · [Nginx upstream 모듈](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
