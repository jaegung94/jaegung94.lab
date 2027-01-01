# Database Docs

RDS, Aurora, ElastiCache 같은 AWS 관리형 데이터베이스 운영 문서를 모아둔 폴더입니다.

## 범위

- RDS/Aurora 클러스터 구성, 운영, 장애 대응
- 파라미터 그룹 튜닝과 변경 관리
- ElastiCache Redis 클러스터 모드 운영

## 문서 목록

| 문서 | 설명 |
|------|------|
| [elasticache-redis-cluster.md](elasticache-redis-cluster.md) | Redis 클러스터 모드 구성과 운영 기준 |
| [rds-aurora-cluster.md](rds-aurora-cluster.md) | Aurora 클러스터 구조, 장애 조치, 운영 포인트 |
| [rds-parameter-group.md](rds-parameter-group.md) | RDS 파라미터 그룹 튜닝과 적용 전략 |

## 함께 볼 문서

- `../../ops/cli/rds-queries.sh`
- `../../ops/sdk/rds_queries.py`
