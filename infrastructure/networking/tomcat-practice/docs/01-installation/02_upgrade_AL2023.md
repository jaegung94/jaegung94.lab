# 02. Tomcat 업그레이드 (Amazon Linux 2023)

이 문서는 Amazon Linux 2023에서 tar.gz로 설치한 Tomcat 10.1.x를 새 패치 버전으로 올리는 절차입니다.
예시는 `/opt/tomcat/current`가 실제 버전 디렉터리를 가리키는 구조를 기준으로 합니다.

```text
/opt/tomcat/
├── apache-tomcat-10.1.54/
├── apache-tomcat-10.1.55/
└── current -> /opt/tomcat/apache-tomcat-10.1.55
```

Tomcat 10.0에서 10.1로 올리거나 Tomcat 9에서 10으로 올리는 작업은 단순 패치 업그레이드가 아니라 마이그레이션입니다.
특히 Tomcat 9 이하에서 10 이상으로 이동하면 Java EE 패키지명이 `javax.*`에서 `jakarta.*`로 바뀌므로 애플리케이션 코드와 의존성 점검이 필요합니다.

---

## 1. 업그레이드 전 확인

```bash
# 현재 Tomcat / Java 버전
/opt/tomcat/current/bin/version.sh
java -version

# 현재 서비스 상태
sudo systemctl status tomcat

# 현재 설치 경로 확인
readlink -f /opt/tomcat/current

# 최근 에러 로그 확인
sudo tail -n 100 /opt/tomcat/current/logs/catalina.out
```

체크할 항목:

- 새 버전의 release notes와 migration guide 확인
- 현재 `conf/`, `webapps/`, `lib/`, `bin/setenv.sh` 변경 사항 백업
- 애플리케이션 WAR 또는 배포 산출물 확보
- 점검 시간과 롤백 기준 합의
- 로드밸런서 또는 리버스 프록시가 있다면 트래픽 제외 방법 확인

---

## 2. 새 버전 다운로드

```bash
# 설치 직전에 공식 다운로드 페이지에서 최신 10.1.x 버전 확인
# 아래 값은 2026-06-14 확인 기준 예시
TOMCAT_OLD="$(/opt/tomcat/current/bin/version.sh | awk -F/ '/Server version/ {print $2}')"
TOMCAT_NEW="10.1.55"
TOMCAT_MAJOR="10"
TOMCAT_ARCHIVE="apache-tomcat-${TOMCAT_NEW}.tar.gz"

cd /tmp
wget https://dlcdn.apache.org/tomcat/tomcat-${TOMCAT_MAJOR}/v${TOMCAT_NEW}/bin/${TOMCAT_ARCHIVE}
wget https://downloads.apache.org/tomcat/tomcat-${TOMCAT_MAJOR}/v${TOMCAT_NEW}/bin/${TOMCAT_ARCHIVE}.sha512
sha512sum -c ${TOMCAT_ARCHIVE}.sha512
```

`TOMCAT_OLD`는 로그와 백업 경로에 남기기 위한 값입니다.
다운로드 URL이 404라면 해당 버전이 archive로 이동했거나 아직 배포되지 않은 것이므로 공식 다운로드 페이지에서 다시 확인합니다.

---

## 3. 백업

```bash
BACKUP_DIR="/opt/tomcat/backup/$(date +%Y%m%d_%H%M%S)"

sudo mkdir -p "${BACKUP_DIR}"
sudo cp -a /opt/tomcat/current/conf "${BACKUP_DIR}/conf"
sudo cp -a /opt/tomcat/current/bin/setenv.sh "${BACKUP_DIR}/setenv.sh"
sudo cp -a /opt/tomcat/current/webapps "${BACKUP_DIR}/webapps"

# 운영 중 CATALINA_BASE를 별도로 두지 않았다면 lib에 JDBC 드라이버 같은 공통 JAR이 있을 수 있음
sudo cp -a /opt/tomcat/current/lib "${BACKUP_DIR}/lib"

sudo chown -R root:root "${BACKUP_DIR}"
sudo find "${BACKUP_DIR}" -type d -exec chmod 750 {} \;
sudo find "${BACKUP_DIR}" -type f -exec chmod 640 {} \;
```

백업에는 비밀번호가 들어간 `tomcat-users.xml`, datasource 설정, 인증서 경로 등이 포함될 수 있습니다.
백업 디렉터리는 레포에 넣지 말고 서버 내부 또는 별도 보관소에 둡니다.

---

## 4. 새 버전 준비

```bash
sudo tar xzf /tmp/${TOMCAT_ARCHIVE} -C /opt/tomcat
sudo chown -R tomcat:tomcat /opt/tomcat/apache-tomcat-${TOMCAT_NEW}
sudo chmod -R u+x /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/bin
sudo chmod -R g+rx /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/bin
```

새 버전에는 기본 설정 파일이 포함되어 있으므로 기존 `conf/`를 그대로 덮어쓰기 전에 차이를 확인합니다.

```bash
diff -ruN /opt/tomcat/current/conf /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/conf | less
```

운영 원칙:

- `server.xml`, `context.xml`, `web.xml`, `logging.properties`는 새 버전 기본값과 기존 운영 설정을 비교 후 병합
- `bin/setenv.sh`는 기존 값을 복사하되 JVM 옵션이 새 Java/Tomcat과 충돌하지 않는지 확인
- JDBC 드라이버나 공통 라이브러리는 가능하면 애플리케이션 `WEB-INF/lib`로 이동
- `webapps/docs`, `webapps/examples`, `webapps/host-manager`는 운영 서버에 두지 않음

---

## 5. 설정과 애플리케이션 이관

```bash
# 설정 이관
sudo rsync -a /opt/tomcat/current/conf/ /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/conf/
sudo cp -a /opt/tomcat/current/bin/setenv.sh /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/bin/setenv.sh

# 애플리케이션 이관
sudo rsync -a --delete /opt/tomcat/current/webapps/ /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/webapps/

# 공통 라이브러리를 사용 중인 경우만 이관
# 기본 Tomcat JAR까지 덮어쓰지 않도록 필요한 외부 JAR만 선별
sudo find /opt/tomcat/current/lib -maxdepth 1 -type f -name "*.jar" -print
```

`lib/` 전체를 무조건 복사하면 새 Tomcat의 기본 JAR을 이전 버전으로 덮어쓸 수 있습니다.
JDBC 드라이버처럼 운영자가 추가한 JAR만 식별해서 복사합니다.

```bash
# 예시: MariaDB JDBC 드라이버만 복사
sudo cp -a /opt/tomcat/current/lib/mariadb-java-client-*.jar \
  /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/lib/
```

---

## 6. 사전 검증

```bash
# 새 버전 자체 버전 확인
/opt/tomcat/apache-tomcat-${TOMCAT_NEW}/bin/version.sh

# server.xml 문법 확인
sudo -u tomcat /opt/tomcat/apache-tomcat-${TOMCAT_NEW}/bin/configtest.sh

# 포트 충돌 확인
sudo ss -tlnp | grep -E ':8080|:8005|:8009|:8443'
```

`configtest.sh`가 실패하면 심볼릭 링크를 바꾸지 말고 새 버전 디렉터리 안의 설정을 먼저 고칩니다.

---

## 7. 전환

단일 인스턴스에서 가장 단순한 전환 절차입니다.

```bash
sudo systemctl stop tomcat

# 중지 확인
sudo ss -tlnp | grep -E ':8080|:8005|:8009|:8443' || true

# current 링크 전환
sudo ln -sfn /opt/tomcat/apache-tomcat-${TOMCAT_NEW} /opt/tomcat/current

# systemd가 링크 변경을 확실히 반영하도록 재시작
sudo systemctl daemon-reload
sudo systemctl start tomcat
```

전환 후 확인:

```bash
sudo systemctl status tomcat
/opt/tomcat/current/bin/version.sh
curl -I http://localhost:8080
sudo tail -n 100 /opt/tomcat/current/logs/catalina.out
```

애플리케이션별 헬스체크가 있다면 Tomcat 기본 페이지보다 애플리케이션 헬스체크를 우선합니다.

```bash
curl -fsS http://localhost:8080/health
```

---

## 8. 롤백

문제가 있으면 원래 버전 디렉터리로 `current` 링크를 되돌립니다.

```bash
TOMCAT_PREVIOUS="/opt/tomcat/apache-tomcat-10.1.54"

sudo systemctl stop tomcat
sudo ln -sfn "${TOMCAT_PREVIOUS}" /opt/tomcat/current
sudo systemctl daemon-reload
sudo systemctl start tomcat

/opt/tomcat/current/bin/version.sh
curl -I http://localhost:8080
sudo tail -n 100 /opt/tomcat/current/logs/catalina.out
```

데이터베이스 스키마 변경이나 애플리케이션 배포가 같이 들어간 경우에는 Tomcat만 되돌려도 복구되지 않을 수 있습니다.
업그레이드와 애플리케이션 릴리스를 분리하면 롤백 판단이 쉬워집니다.

---

## 9. 마이그레이션 주의점

### Tomcat 10.1.x 안에서 패치 업그레이드

대부분 하위 호환을 목표로 하지만, 설정 기본값이나 버그 수정 때문에 동작이 달라질 수 있습니다.
공식 migration guide의 `Upgrading 10.1.x`와 configuration file differences를 확인합니다.

특히 확인할 항목:

- `server.xml` 커넥터 속성 기본값 변경
- `context.xml` 세션/쿠키 동작
- `web.xml` 기본 서블릿/JSP 설정
- `logging.properties` 로그 핸들러와 파일명
- Tomcat Native 사용 시 요구 버전

### Tomcat 10.0.x에서 10.1.x로 이동

Tomcat 10.1.x는 Java 11 이상이 필요합니다.
Java 17을 쓰는 이 레포의 기본 전제와는 맞지만, 오래된 서버에서 Java 8로 실행 중이었다면 Java 업그레이드가 먼저입니다.

### Tomcat 9.x 이하에서 10.x로 이동

Tomcat 10 이상은 Jakarta EE 네임스페이스를 사용합니다.
애플리케이션이 `javax.servlet.*`, `javax.websocket.*`, `javax.el.*` 등을 직접 참조하면 `jakarta.*` 기준으로 재컴파일해야 합니다.
자동 변환 도구를 사용할 수 있지만 운영 배포 전에는 빌드 산출물과 런타임 테스트를 반드시 분리해서 검증합니다.

---

## 10. 정리 작업

새 버전이 안정화된 뒤 오래된 버전 디렉터리를 정리합니다.
바로 삭제하지 말고 최소 1회 배포 주기 또는 조직의 보관 정책만큼 유지합니다.

```bash
# 현재 사용 중인 경로 확인
readlink -f /opt/tomcat/current

# 오래된 버전 후보 확인
ls -ld /opt/tomcat/apache-tomcat-*

# 보관 후 삭제는 운영 정책에 따라 수행
# sudo rm -rf /opt/tomcat/apache-tomcat-10.1.54
```

---

## 참고한 공식 문서

- Apache Tomcat 10 다운로드: https://tomcat.apache.org/download-10.cgi
- Tomcat 10.1 migration guide: https://tomcat.apache.org/migration-10.1.html
- Tomcat 10 migration guide: https://tomcat.apache.org/migration-10.html
