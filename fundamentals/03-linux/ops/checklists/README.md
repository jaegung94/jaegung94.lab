# 운영 체크리스트

반복 점검에서 누락을 줄이기 위한 체크리스트다. 체크 완료만 기록하지 말고 이상 징후, 명령 출력 요약, 담당자와 시간을 함께 남긴다.

| 파일 | 사용하는 시점 | 범위 |
|---|---|---|
| [server-baseline.md](server-baseline.md) | 신규 서버 인수 또는 정기 기본 점검 | 시스템·네트워크·SSH·권한 |
| [pre-deploy.md](pre-deploy.md) | 배포 직전 | 리소스 여유·변경 영향·롤백·로그 확인 |

`server-baseline.md`의 빠른 명령은 `../scripts/`의 읽기 전용 점검 스크립트를 사용한다.

[모니터링 명령어](monitoring.md)
