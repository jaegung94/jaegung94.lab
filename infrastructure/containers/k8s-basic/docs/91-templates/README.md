# Kubernetes 문서 템플릿

이 디렉터리는 반복해서 작성하는 운영 문서의 기본 틀을 제공합니다. 서비스 설명서, 런북, 장애 보고서를 같은 구조로 작성해 문서 품질과 검토 속도를 일정하게 유지하는 것이 목적입니다.

## 빠른 선택 기준

| 작성할 문서 | 사용할 템플릿 | 설명 |
|-------------|---------------|------|
| 기술 설명/가이드 | [service-doc.md](service-doc.md) | 개요, 동작 원리, YAML 예시, Best Practice, 트러블슈팅 |
| 운영 절차 | [runbook.md](runbook.md) | 사전 체크, 실행 단계, 완료 확인, 롤백, 모니터링 |
| 장애 회고 | [incident-report.md](incident-report.md) | 요약, 타임라인, 원인, 조치, 재발 방지 |

## 문서 순서

1. [service-doc.md](service-doc.md) - 새 Kubernetes 주제 문서 작성용 기본 템플릿
2. [runbook.md](runbook.md) - 반복 운영 작업과 변경 작업용 절차 템플릿
3. [incident-report.md](incident-report.md) - 장애 분석과 후속 조치 기록 템플릿

## 운영 기준 결론

- 새 기술 문서는 [service-doc.md](service-doc.md)를 복사해 주제별 예시와 트러블슈팅을 채웁니다.
- 운영 변경은 실행 전 [runbook.md](runbook.md) 형식으로 사전 체크와 롤백을 명확히 합니다.
- 장애 보고서는 사실, 시간, 증거, 재발 방지 대책을 분리해 작성합니다.
- 템플릿의 빈 항목은 남겨두지 말고 실제 서비스나 작업에 맞게 삭제하거나 구체화합니다.
