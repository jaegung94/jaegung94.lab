# 진단 스크립트

운영 서버의 현재 상태를 빠르게 수집하는 읽기 전용 진단 스크립트다. `bash ops/scripts/<파일명>`으로 실행한다. 일부 정보는 권한에 따라 생략될 수 있다.

| 파일 | 확인 내용 | 인자 / 주의사항 |
|---|---|---|
| [system-summary.sh](system-summary.sh) | 호스트·커널·uptime·CPU·메모리·디스크·CPU 상위 프로세스 | 기본 시스템 현황 수집용 |
| [memory-check.sh](memory-check.sh) | 메모리, swap, vmstat, `/proc/meminfo`, 최근 OOM 로그 | 5초 동안 vmstat를 수집한다 |
| [disk-check.sh](disk-check.sh) | 파일시스템·inode·마운트·블록 장치·상위 용량 경로 | 첫 인자로 검사 경로 지정 가능. 기본값은 `/` |
| [network-summary.sh](network-summary.sh) | IP·라우팅·DNS·리스닝 소켓·TCP·NIC 카운터 | 프로세스/PID 조회는 권한이 필요할 수 있다 |
| [tcp-connection-summary.sh](tcp-connection-summary.sh) | TCP 상태별 연결 수와 상위 원격 endpoint | `ss` 출력 기준이므로 컨테이너 네트워크는 별도 확인 |
| [conntrack-check.sh](conntrack-check.sh) | conntrack 현재/최대 테이블 수와 통계 | `conntrack` 패키지가 없으면 sysctl 값만 출력 |
| [systemd-failed-units.sh](systemd-failed-units.sh) | 실패한 systemd unit과 최근 1시간 경고 이상 로그 | systemd 환경에서 사용 |
| [log-error-summary.sh](log-error-summary.sh) | journal의 error·failed·timeout 등 키워드 로그 | 첫 인자로 기간 지정. 예: `bash .../log-error-summary.sh '6 hours ago'` |
| [security-baseline-check.sh](security-baseline-check.sh) | SSH 설정, sudo/wheel, world-writable 디렉터리, SUID 파일 | `/` 탐색을 수행하므로 시간이 걸릴 수 있으며 root 권한에서 더 많은 결과가 나온다 |

출력에는 hostname, IP, 사용자명, 서비스명이 포함될 수 있다. 티켓이나 저장소에 공유하기 전에 민감 정보를 제거한다.
