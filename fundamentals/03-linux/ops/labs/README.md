# 실습

실습은 로컬 개발 환경 또는 별도 VM에서 수행한다. 일부 파일은 block device, 방화벽, systemd를 변경하므로 운영 서버에서는 실행하지 않는다.

| 폴더 | 파일 | 실습 내용 | 위험 수준 |
|---|---|---|---|
| [systemd/](systemd/README.md) | `hello.service`, `hello.timer` | oneshot service와 매분 실행 timer | 낮음 — `/etc/systemd/system`에 복사 시 sudo 필요 |
| [networking/](networking/README.md) | `tcpdump-http.md` | 로컬 HTTP 트래픽 캡처 | 낮음 — tcpdump 실행에 sudo 필요 |
| [networking/](networking/README.md) | `iptables-drop-test.sh` | 8080/TCP 차단 규칙을 수동으로 시험 | 높음 — 방화벽 규칙 변경 |
| [storage/](storage/README.md) | `loop-device-lvm.md` | loop device 기반 LVM 생성·정리 | 높음 — block device/LVM 변경 |
| [storage/](storage/README.md) | `inode-full-lab.sh` | 작은 파일을 만들어 inode 사용량 관찰 | 낮음 — 기본 경로는 `/tmp/inode-lab` |
| [security/](security/README.md) | `file-permission-lab.sh` | `600`과 `644` 파일 권한 비교 | 낮음 — 기본 경로는 `/tmp/permission-lab` |

각 하위 폴더 README에 파일별 실행과 정리 방법을 적는다.
