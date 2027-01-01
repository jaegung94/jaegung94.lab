# Storage Docs

S3, EFS, ECR 등 AWS 스토리지와 이미지 저장소 운영 문서를 모아둔 폴더입니다.

## 범위

- S3 스토리지 클래스와 Lifecycle 정책
- EFS Access Point, Standard/IA 비용 최적화
- ECR 이미지 Lifecycle 정책과 저장소 관리

## 문서 목록

| 문서 | 설명 |
|------|------|
| [ecr-lifecycle-policy.md](ecr-lifecycle-policy.md) | ECR 이미지 정리와 Lifecycle 정책 |
| [efs-access-point.md](efs-access-point.md) | EFS Access Point 구성과 권한 모델 |
| [efs-standard-ia-best-practice.md](efs-standard-ia-best-practice.md) | EFS Standard/IA 비용 최적화 |
| [s3-lifecycle-intelligent-tiering.md](s3-lifecycle-intelligent-tiering.md) | S3 Lifecycle와 Intelligent-Tiering 운영 |

## 함께 볼 문서

- `../../ops/cli/s3-rds-queries.sh`
- `../../ops/sdk/s3_queries.py`
