# 설정 예시

운영 환경에 그대로 적용하는 파일이 아니라 검토와 환경별 조정을 위한 예시다. 적용 전 문법 검사, 변경 관리, 롤백 계획을 준비한다.

| 폴더 | 파일 | 목적 | 적용 전 확인 |
|---|---|---|---|
| [sysctl/](sysctl/README.md) | `network-tuning.conf` | listen backlog, TCP timeout/keepalive, ephemeral port 범위 예시 | 트래픽 패턴·커널 버전·기존 sysctl 값 |
| [sysctl/](sysctl/README.md) | `file-limits.conf` | 시스템 파일 디스크립터 상한 예시 | 서비스별 `LimitNOFILE`, 메모리 여유 |
| [systemd/](systemd/README.md) | `example.service` | Python HTTP 서버를 실행하는 서비스 unit 예시 | `User`, `WorkingDirectory`, `ExecStart`, 보안 옵션 |
| [systemd/](systemd/README.md) | `example.timer` | 10분 간격 실행 timer 예시 | 연결할 service 이름과 실행 중복 정책 |
| [limits/](limits/README.md) | `limits.conf.example` | 로그인 세션의 nofile/nproc 제한 예시 | PAM 적용 여부와 systemd 서비스에는 별도 설정이 필요함 |
| [ssh/](ssh/README.md) | `sshd_config.hardening.example` | root/password 로그인 등 SSH 보안 정책 예시 | 현재 접속을 유지한 상태에서 `sshd -t`로 검증 |

각 하위 폴더 README에는 대상 파일과 안전한 적용 방법을 설명한다.
