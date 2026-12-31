# Tomcat Incident Runbook

## 1. 상태 확인

```bash
systemctl status tomcat
ps -ef | grep '[t]omcat'
ss -lntp | grep 8080
```

## 2. 로그 확인

```bash
tail -n 200 /opt/tomcat/current/logs/catalina.out
tail -n 200 /opt/tomcat/current/logs/localhost.*.log
tail -n 200 /opt/tomcat/current/logs/access*.log
```

## 3. JVM 확인

```bash
jcmd $(pgrep -f 'org.apache.catalina.startup.Bootstrap') VM.flags
jcmd $(pgrep -f 'org.apache.catalina.startup.Bootstrap') GC.heap_info
jcmd $(pgrep -f 'org.apache.catalina.startup.Bootstrap') Thread.print | head -200
```

## 4. 조치 기준

| 증상 | 우선 조치 |
|------|-----------|
| 포트 미리스닝 | systemd 상태와 catalina.out 확인 |
| 5xx 증가 | 애플리케이션 로그, DB 연결, thread dump 확인 |
| OOM | heap dump 확보 후 재시작 |
| 응답 지연 | thread dump, GC log, connection pool 확인 |

## 5. 사례: OOM + CPU peak + Recv-Q 증가

### 증상

- Tomcat에서 `OutOfMemoryError` 발생
- CPU 사용률이 급격히 상승하거나 peak 상태 유지
- `netstat`/`ss`에서 Tomcat 포트의 `Recv-Q`가 계속 증가
- 요청 타임아웃, 5xx, health check 실패 발생

`Recv-Q` 증가는 커널이 받은 데이터를 Tomcat 프로세스가 제때 읽지 못한다는 신호입니다.
OOM 이후 JVM이 Full GC 반복, 스레드 고갈, 교착, 애플리케이션 루프에 빠지면 연결은 살아 있어도 요청 처리가 멈출 수 있습니다.

### 즉시 수집

```bash
TOMCAT_PID=$(pgrep -f 'org.apache.catalina.startup.Bootstrap')
TS=$(date +%Y%m%d_%H%M%S)

systemctl status tomcat
journalctl -u tomcat -n 200 --no-pager
tail -n 200 /opt/tomcat/current/logs/catalina.out

top -b -n 1 -H -p ${TOMCAT_PID} | head -80
jcmd ${TOMCAT_PID} GC.heap_info
jstat -gcutil ${TOMCAT_PID} 1000 5
jcmd ${TOMCAT_PID} Thread.print > /tmp/tomcat_thread_${TS}.txt

ss -ltnp | grep ':8080'
ss -tanp | grep ':8080' | head -100
```

JVM이 살아 있고 시간이 허용되면 heap dump를 남깁니다.

```bash
jcmd ${TOMCAT_PID} GC.heap_dump /tmp/tomcat_heap_${TS}.hprof
```

heap dump가 너무 오래 걸리거나 장애 영향이 커지는 상황이면 복구를 우선합니다.

### 복구

```bash
sudo systemctl restart tomcat

sudo systemctl status tomcat
curl -fsS http://localhost:8080/health || curl -I http://localhost:8080
tail -n 100 /opt/tomcat/current/logs/catalina.out
ss -ltnp | grep ':8080'
```

재기동 후 확인 기준:

- health check 정상
- `Recv-Q` 증가 멈춤
- 5xx/timeout 감소
- CPU 사용률 정상 범위 복귀
- catalina.out에 OOM 또는 재기동 루프 없음

### 사후 분석

```bash
grep -iE 'OutOfMemoryError|java heap space|Metaspace|unable to create new native thread|Killed process' \
  /opt/tomcat/current/logs/catalina.out /var/log/messages

grep -hE ' 5[0-9][0-9] ' /opt/tomcat/current/logs/access* | tail -100
```

확인할 원인:

- 메모리 누수 또는 과도한 캐시 적재
- 특정 API 트래픽 급증
- DB 커넥션 풀 고갈 또는 slow query
- 외부 API 지연으로 Tomcat worker thread 점유
- 최근 배포 후 객체 수, 스레드 수, 응답 시간 증가
- JVM heap 크기와 서버 메모리 사이즈 불일치

재발 방지:

- `-XX:+HeapDumpOnOutOfMemoryError`, `-XX:+ExitOnOutOfMemoryError` 적용 검토
- GC log, heap 사용률, busy thread, thread count, fd count 모니터링
- `Recv-Q`/`Send-Q`, 5xx, upstream timeout 알림 추가
- OOM 발생 시 자동 재시작은 가능하지만 원인 분석 자료가 남도록 dump/log 경로 먼저 설계
