# 20. 트러블슈팅

## 시작 실패

### 증상: 서비스 시작 안 됨

```bash
# 1. systemd 상태 확인
sudo systemctl status tomcat
sudo journalctl -xe -u tomcat

# 2. catalina.out 확인 (가장 중요)
sudo tail -100 /opt/tomcat/logs/catalina.out

# 3. 포트 충돌 확인
sudo ss -tlnp | grep :8080
sudo fuser 8080/tcp

# 4. 설정 파일 문법 오류 확인
sudo -u tomcat /opt/tomcat/bin/configtest.sh
```

### 증상: 포트 이미 사용 중

```bash
# 어떤 프로세스가 8080 사용 중인지 확인
sudo ss -tlnp | grep :8080
sudo fuser -v 8080/tcp

# PID 확인 후 프로세스 종료
sudo kill -9 <PID>

# 또는 Tomcat 포트 변경 (server.xml)
<Connector port="8090" .../>
```

### 증상: JAVA_HOME 설정 오류

```bash
# 오류: Cannot find java
# JAVA_HOME 확인
echo $JAVA_HOME
java -version
which java

# setenv.sh에 명시적으로 설정
echo 'export JAVA_HOME=/usr/lib/jvm/java-17-amazon-corretto.x86_64' >> /opt/tomcat/bin/setenv.sh
```

---

## 애플리케이션 배포 오류

### 증상: WAR 배포 후 404

```bash
# webapps/ 디렉토리 확인
ls /opt/tomcat/webapps/

# WAR 압축 해제 여부 확인 (unpackWARs="true" 필요)
# WEB-INF/web.xml 유무 확인
ls /opt/tomcat/webapps/myapp/WEB-INF/

# localhost.YYYY-MM-DD.log 확인 (앱별 오류)
cat /opt/tomcat/logs/localhost.$(date +%Y-%m-%d).log

# Context 설정 오류 확인
sudo -u tomcat /opt/tomcat/bin/configtest.sh
```

### 증상: 클래스 로딩 오류

```bash
# catalina.out에서 ClassNotFoundException 확인
grep "ClassNotFoundException\|NoClassDefFoundError" /opt/tomcat/logs/catalina.out

# WEB-INF/lib 확인
ls /opt/tomcat/webapps/myapp/WEB-INF/lib/

# 충돌 클래스 확인 (같은 클래스가 여러 JAR에 존재하는 경우)
find /opt/tomcat -name "*.jar" -exec jar -tf {} \; 2>/dev/null | grep "com/example/MyClass" | sort
```

### 증상: Tomcat 10에서 javax.servlet 오류

```
jakarta.servlet 패키지로 변경 필요
```

```bash
# 오류: java.lang.ClassNotFoundException: javax.servlet.http.HttpServlet
# Tomcat 10+는 jakarta.servlet 사용 (javax.servlet 제거됨)

# 해결 방법 1: Tomcat 9로 다운그레이드
# 해결 방법 2: 코드에서 javax.* → jakarta.* 변경
# 해결 방법 3: jakarta-migration 도구 사용
java -jar jakartaee-migration-1.0.6-shaded.jar myapp.war myapp-jakarta.war
```

---

## OutOfMemoryError (OOM)

### 실전 사례: OOM 이후 CPU peak + Recv-Q 증가

#### 상황

Tomcat에서 OOM이 발생한 뒤 CPU 사용률이 peak를 찍고, 요청 처리가 거의 멈춘 상태가 될 수 있습니다.
이때 `netstat` 또는 `ss`로 확인하면 Tomcat 포트의 `Recv-Q`가 계속 증가하는 현상이 같이 보일 수 있습니다.

```bash
# CPU / 메모리 확인
top -Hp $(pgrep -f 'org.apache.catalina.startup.Bootstrap')
free -m

# Tomcat 포트의 큐 상태 확인
sudo netstat -antp | grep ':8080'
sudo ss -tanp | grep ':8080'

# 예시
# Proto Recv-Q Send-Q Local Address Foreign Address State       PID/Program name
# tcp      128      0 10.0.1.10:8080 10.0.2.20:53210 ESTABLISHED 1234/java
```

`Recv-Q`는 커널이 받은 데이터를 애플리케이션 프로세스가 아직 읽지 못하고 있는 큐입니다.
Tomcat JVM이 OOM, Full GC 반복, 스레드 고갈, 교착, 애플리케이션 무한 루프 등으로 요청을 처리하지 못하면 클라이언트 연결은 살아 있어도 `Recv-Q`가 계속 쌓일 수 있습니다.
이 상태에서는 신규 요청이 타임아웃되거나 5xx로 전환될 가능성이 높습니다.

#### 즉시 확인할 것

```bash
TOMCAT_PID=$(pgrep -f 'org.apache.catalina.startup.Bootstrap')

# 1. systemd 상태와 최근 로그
sudo systemctl status tomcat
sudo journalctl -u tomcat -n 200 --no-pager
sudo tail -n 200 /opt/tomcat/current/logs/catalina.out

# 2. OOM 흔적
sudo grep -iE 'OutOfMemoryError|java heap space|Metaspace|unable to create new native thread|Killed process' \
  /opt/tomcat/current/logs/catalina.out /var/log/messages

# 3. JVM 상태
jcmd ${TOMCAT_PID} GC.heap_info
jstat -gcutil ${TOMCAT_PID} 1000 5
jcmd ${TOMCAT_PID} Thread.print > /tmp/tomcat_thread_$(date +%Y%m%d_%H%M%S).txt

# 4. 연결 큐와 포트 상태
sudo ss -ltnp | grep ':8080'
sudo ss -tanp | grep ':8080' | head -50
```

운영 중이면 재기동 전에 가능한 범위에서 증거를 먼저 남깁니다.
다만 JVM이 응답하지 않거나 서비스 영향이 계속 커지면 덤프 수집보다 복구를 우선합니다.

```bash
# 가능할 때만 수행: 힙 덤프는 크고 오래 걸릴 수 있음
jcmd ${TOMCAT_PID} GC.heap_dump /tmp/tomcat_heap_$(date +%Y%m%d_%H%M%S).hprof
```

#### 응급 조치

Tomcat JVM이 OOM 이후 정상 요청 처리를 회복하지 못하고 `Recv-Q`가 계속 증가한다면 systemd로 재기동합니다.

```bash
# 재기동
sudo systemctl restart tomcat

# 기동 확인
sudo systemctl status tomcat
/opt/tomcat/current/bin/version.sh
curl -fsS http://localhost:8080/health || curl -I http://localhost:8080

# 재기동 후 큐가 줄어드는지 확인
watch -n 1 "ss -ltnp | grep ':8080'; ss -tanp | grep ':8080' | head"
```

재기동 후에도 `Recv-Q`가 다시 증가하면 Tomcat 문제가 아니라 애플리케이션 내부 병목, DB 커넥션 고갈, 외부 API 지연, 로드밸런서 재시도 폭증일 수 있습니다.
이 경우 thread dump, access log의 지연 URI, DB connection pool 상태를 같이 확인합니다.

#### 사후 분석 포인트

- OOM 종류: `Java heap space`, `Metaspace`, `unable to create new native thread`, container/OS OOM kill
- OOM 직전 트래픽 증가 여부: access log의 요청 수, 특정 URI 집중 여부
- Full GC 반복 여부: GC log의 pause time, old 영역 회수 실패 여부
- 스레드 상태: `RUNNABLE` 폭증, `BLOCKED`, DB/API 호출 대기, deadlock
- DB 커넥션 풀: active connection 고갈, slow query, connection leak
- 배포 영향: 최근 릴리스 후 메모리 사용량 또는 스레드 수 증가 여부

#### 재발 방지

```bash
# OOM 발생 시 힙 덤프와 종료 동작 설정 예시
export CATALINA_OPTS="$CATALINA_OPTS -XX:+HeapDumpOnOutOfMemoryError"
export CATALINA_OPTS="$CATALINA_OPTS -XX:HeapDumpPath=/var/log/tomcat/heapdump"
export CATALINA_OPTS="$CATALINA_OPTS -XX:+ExitOnOutOfMemoryError"
```

재기동으로 서비스는 복구할 수 있지만 원인은 사라지지 않습니다.
운영에서는 다음 항목을 모니터링에 추가합니다.

- JVM heap 사용률, old gen 사용률, Full GC 횟수와 시간
- Tomcat busy threads, max threads, request count, error count
- 포트별 `Recv-Q`/`Send-Q`
- 프로세스 RSS, thread count, file descriptor count
- 5xx 비율, upstream timeout, 애플리케이션 health check 실패

### 힙 메모리 부족

```bash
# 오류: java.lang.OutOfMemoryError: Java heap space

# 1. 현재 힙 사용량 확인
jmap -heap $(pgrep -f tomcat)

# 2. 힙 크기 증가 (setenv.sh)
export CATALINA_OPTS="-Xms1g -Xmx4g ..."

# 3. 힙 덤프 분석 (OOM 시 자동 덤프 활성화)
export CATALINA_OPTS="$CATALINA_OPTS -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/tmp/heap.hprof"

# 4. 힙 덤프를 Eclipse MAT 또는 VisualVM으로 분석
# 메모리 누수 가능성 있는 객체 확인
```

### Metaspace 부족

```bash
# 오류: java.lang.OutOfMemoryError: Metaspace

# 클래스 로딩 수 확인 (너무 많으면 MetaspaceSize 증가)
jstat -class $(pgrep -f tomcat)

# 해결: MetaspaceSize 증가
export CATALINA_OPTS="$CATALINA_OPTS -XX:MetaspaceSize=256m -XX:MaxMetaspaceSize=512m"
```

### 스레드 OOM

```bash
# 오류: java.lang.OutOfMemoryError: unable to create new native thread

# 현재 스레드 수 확인
cat /proc/$(pgrep -f tomcat)/status | grep Threads

# OS 제한 확인
ulimit -u  # 최대 프로세스/스레드 수
cat /proc/sys/kernel/threads-max

# 해결: maxThreads 감소 또는 OS 한계 증가
```

---

## 느린 응답 / 스레드 교착

### 스레드 덤프 분석

```bash
# 스레드 덤프 수집 (10초 간격으로 3회)
for i in 1 2 3; do
    jstack $(pgrep -f tomcat) > /tmp/thread_dump_${i}.txt
    sleep 10
done

# 교착 상태 확인
grep -A5 "deadlock\|BLOCKED" /tmp/thread_dump_1.txt

# 오래 실행 중인 요청 확인 (StuckThreadDetectionValve 설정 필요)
grep "appears to have stuck" /opt/tomcat/logs/catalina.out
```

### DB 커넥션 풀 고갈

```bash
# 증상: 요청이 maxWaitMillis 후 에러
# 오류: Cannot get a connection, pool error Timeout waiting for idle object

# 현재 DB 연결 수 확인 (MySQL)
mysql -u root -p -e "SHOW STATUS LIKE 'Threads_connected';"
mysql -u root -p -e "SHOW PROCESSLIST;"

# 커넥션 풀 크기 증가 (context.xml)
# maxTotal 값 증가
# removeAbandoned="true" 활성화 (누수된 커넥션 자동 회수)
```

---

## 메모리 누수

```bash
# 증상: 시간이 지남에 따라 메모리 계속 증가, OOM 발생

# 1. 힙 히스토그램으로 증가하는 클래스 확인
jmap -histo:live $(pgrep -f tomcat) | head -30

# 2. 주요 원인
# - ThreadLocal 미정리
# - 정적(static) 컬렉션에 객체 계속 추가
# - JDBC 드라이버 deregister 미처리
# - 이벤트 리스너 등록 후 해제 미처리
# - 캐시에서 객체 제거 미처리

# 3. ThreadLocal 누수 확인
# catalina.out에서 ThreadLocal 관련 경고 확인
grep -i "ThreadLocal" /opt/tomcat/logs/catalina.out

# 4. 앱 재배포(undeploy/deploy) 시 메모리 해제 여부 확인
# 재배포 전후 jmap 비교
```

---

## 자주 발생하는 오류 목록

### ClassCastException

```bash
# 원인: 같은 클래스가 다른 ClassLoader에서 로드됨
# 해결:
# - lib/에 배치한 클래스가 WEB-INF/lib/에도 있는지 확인
# - 클래스 배치 위치 통일
```

### Connection reset by peer

```bash
# 원인: 클라이언트가 응답을 받기 전에 연결 종료
# 주로 타임아웃, 클라이언트 종료 등 정상적 경우도 포함
# catalina.out에서 반복 발생 시 connectionTimeout 조정
```

### PermGen space (Java 8 이하)

```bash
# Java 8+에서는 Metaspace로 대체됨
# Java 7 이하: -XX:MaxPermSize=256m
```

---

## 진단 명령어 모음

```bash
# Tomcat 프로세스 정보
ps -ef | grep tomcat
ls -la /proc/$(pgrep -f tomcat)/fd | wc -l  # 파일 디스크립터 수

# 로그 요약
grep -c "ERROR\|SEVERE\|Exception" /opt/tomcat/logs/catalina.out  # 에러 수
grep -h "SEVERE\|ERROR" /opt/tomcat/logs/catalina.out | tail -20  # 최근 에러

# GC 상태
jstat -gc $(pgrep -f tomcat) 1000 10  # 1초마다 10회

# 힙 메모리 사용률 (빠른 확인)
jcmd $(pgrep -f tomcat) GC.heap_info

# 클래스 로딩 수
jstat -class $(pgrep -f tomcat)

# 포트 연결 상태
sudo ss -s  # 소켓 요약
sudo ss -tn | grep 8080 | awk '{print $1}' | sort | uniq -c  # 상태별 연결 수
```
