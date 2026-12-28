# 공용 자료

[전체 목차](../README.md) · [출처](../SOURCES.md)

Docker, etcd, Harbor, Helm, Karpenter, KEDA, Kyverno 문서 중 같은 양식을 한 번씩만 보관합니다. 자신의 실습 폴더에 필요한 양식을 복사해 작성하세요.

| 문서 | 용도 |
| --- | --- |
| [서비스 설명](templates/service-doc.md) | 동작 원리와 설정 기록 |
| [런북](templates/runbook.md) | 작업 절차와 검증 방법 |
| [장애 보고서](templates/incident-report.md) | Docker, etcd, Harbor, KEDA의 `90-standards/` 기준 |
| [장애 보고서 변형](templates/incident-report-rules.md) | Helm, Karpenter, Kyverno의 원본 `rules/` 참조 문구 보존 |

[서버 설치 보조 스크립트](ops/ssh-fanout.sh)는 [Nginx](../labs/networking/nginx-practice/ops/bulk-install/README.md)와 [HAProxy](../labs/networking/haproxy-practice/ops/bulk-install/README.md)에서 함께 사용합니다. 대상 서버에 파일을 복사하고 관리자 권한으로 실행하므로 인벤토리와 스크립트 내용을 먼저 확인하세요.
