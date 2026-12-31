[jaegung94.lab](../../README.md) / [Automation](../README.md)

# 운영 문서 양식

| 양식 | 기록할 내용 |
| --- | --- |
| [서비스 설명서](templates/service-doc.md) | 서비스 구성과 동작 원리, 주요 설정 |
| [런북](templates/runbook.md) | 작업 조건, 실행 절차, 결과 확인과 복구 |
| [장애 보고서](templates/incident-report.md) | 장애 영향, 시간대별 대응, 원인과 후속 조치 |

실습 폴더에 필요한 양식을 복사해 작성합니다. Helm, Karpenter, Kyverno 문서에는 기존 `rules/` 경로를 참조하는 [장애 보고서 양식](templates/incident-report-rules.md)이 따로 있습니다.

## 서버 설치 보조 스크립트

[ssh-fanout.sh](ops/ssh-fanout.sh)는 [NGINX](../../infrastructure/networking/nginx-practice/ops/bulk-install/README.md)와 [HAProxy](../../infrastructure/networking/haproxy-practice/ops/bulk-install/README.md) 실습에서 함께 사용합니다. 원격 서버에 파일을 복사하고 관리자 권한으로 실행하므로 대상 목록과 스크립트를 먼저 확인하세요.
