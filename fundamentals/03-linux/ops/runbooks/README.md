# 장애 대응 런북

증상 발생 시 관측 → 범위 확인 → 원인 분류 순서로 실행하는 절차다. 명령을 실행하기 전 대상 호스트와 서비스명을 확인하고, 변경·재시작·삭제는 승인 절차에 따라 별도로 수행한다.

| 파일 | 시작 조건 | 핵심 확인 |
|---|---|---|
| [high-cpu.md](high-cpu.md) | CPU 또는 load average 상승 | 프로세스별 CPU, user/system/iowait 구분 |
| [high-memory.md](high-memory.md) | 메모리 부족, swap 증가, OOM | RSS, `/proc/meminfo`, OOM 로그 |
| [disk-full.md](disk-full.md) | 파일시스템/inode 부족, 쓰기 실패 | byte/inode 사용량, deleted-open 파일 |
| [network-timeout.md](network-timeout.md) | 연결 timeout 또는 간헐적 끊김 | 라우팅·DNS·TCP 상태·패킷 |
| [systemd-service-failed.md](systemd-service-failed.md) | unit failed 또는 재시작 반복 | exit code, journal, unit 설정 |
