# Security Docs

AWS 인증, IAM, IMDS, CloudTrail, WAF 등 보안 운영 문서를 모아둔 폴더입니다.

## 범위

- AWS 자격 증명과 프로파일 관리
- IAM Permission Boundary와 최소 권한 설계
- IMDS, SHA-256, CloudTrail 감사, WAF Rate Limiting

## 문서 목록

| 문서 | 설명 |
|------|------|
| [aws-credentials.md](aws-credentials.md) | AWS 자격 증명 파일과 프로파일 관리 |
| [aws-security-imds.md](aws-security-imds.md) | IMDSv2 동작과 보안 설정 |
| [aws-security-sha256-usage.md](aws-security-sha256-usage.md) | SHA-256 사용 맥락과 검증 기준 |
| `cloudtrail-security-audit.md` | CloudTrail 기반 보안 감사 자동화 |
| [iam-permission-boundary.md](iam-permission-boundary.md) | Permission Boundary 설계 패턴 |
| [waf-rate-limiting.md](waf-rate-limiting.md) | WAF Rate Limiting 규칙 구성 |

## 함께 볼 문서

- `../../ops/cli/iam-queries.sh`
- `../../ops/sdk/iam_queries.py`
