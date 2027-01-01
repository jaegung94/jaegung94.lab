# sysctl 예시

커널 파라미터 예시다. `sysctl --system`을 바로 실행하지 말고, 값을 하나씩 검토한 뒤 스테이징 환경에서 검증한다.

| 파일 | 내용 |
|---|---|
| [network-tuning.conf](network-tuning.conf) | backlog, SYN 대기열, FIN timeout, TCP keepalive, 로컬 포트 범위 |
| [file-limits.conf](file-limits.conf) | 시스템 전체 파일 핸들 상한인 `fs.file-max`, 프로세스별 상한인 `fs.nr_open` |

임시 적용은 `sudo sysctl -w key=value`, 파일 문법 확인은 `sudo sysctl -p <파일>`로 한다. 서비스 단위 파일 디스크립터 제한은 sysctl이 아니라 systemd의 `LimitNOFILE=`을 사용한다.
