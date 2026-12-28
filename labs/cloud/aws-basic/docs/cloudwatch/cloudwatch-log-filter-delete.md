# CloudWatch Logs 필터 기반 로그 삭제

## 1. 개요
- CloudWatch Logs는 로그 그룹 안의 개별 로그 이벤트만 선택해서 삭제하는 API를 제공하지 않습니다.
- 특정 문자열이나 조건에 맞는 로그만 지우고 싶다면, 실제로는 매칭 이벤트가 포함된 로그 스트림 전체 삭제, 로그 그룹 재생성, 보존 기간 조정 중 하나를 선택해야 합니다.
- 이 문서는 필터에 매칭되는 이벤트가 포함된 로그 스트림을 찾고, dry-run 검토 후 삭제하는 운영 절차를 정리합니다.

## 2. 핵심 제약

CloudWatch Logs에서 가능한 삭제 단위는 다음과 같습니다.

| 삭제 단위 | 가능 여부 | API |
|-----------|-----------|-----|
| 개별 로그 이벤트 | 불가 | 없음 |
| 로그 스트림 전체 | 가능 | `logs:DeleteLogStream` |
| 로그 그룹 전체 | 가능 | `logs:DeleteLogGroup` |
| 보존 기간 경과 데이터 | 가능 | `logs:PutRetentionPolicy` |

따라서 “필터에 걸린 일부 로그 이벤트만 삭제”는 직접 처리할 수 없습니다. 특정 이벤트가 들어 있는 로그 스트림을 삭제하면, 같은 스트림 안의 다른 정상 로그도 함께 삭제됩니다.

## 3. 스크립트 사용법

스크립트 위치:

```bash
ops/cli/cloudwatch-delete-filtered-log-streams.sh
```

실행 권한 부여:

```bash
chmod +x ops/cli/cloudwatch-delete-filtered-log-streams.sh
```

기본은 dry-run입니다.

```bash
./ops/cli/cloudwatch-delete-filtered-log-streams.sh \
  --log-group /aws/lambda/my-function \
  --filter-pattern '"ERROR"'
```

특정 시간 범위와 requestId로 대상 로그 스트림을 찾습니다.

```bash
./ops/cli/cloudwatch-delete-filtered-log-streams.sh \
  --log-group /aws/eks/prod/application \
  --filter-pattern '"requestId=abc-123"' \
  --start-time '2026-07-07 10:00:00' \
  --end-time '2026-07-07 12:00:00'
```

실제 삭제는 `--execute`를 추가해야 합니다. 확인 프롬프트에서 `DELETE`를 입력해야 삭제됩니다.

```bash
./ops/cli/cloudwatch-delete-filtered-log-streams.sh \
  --log-group /aws/eks/prod/application \
  --filter-pattern '"requestId=abc-123"' \
  --start-time '2026-07-07 10:00:00' \
  --end-time '2026-07-07 12:00:00' \
  --execute
```

자동화 환경에서 확인 프롬프트를 생략하려면 `--yes`를 함께 사용합니다.

```bash
./ops/cli/cloudwatch-delete-filtered-log-streams.sh \
  --log-group /aws/lambda/my-function \
  --filter-pattern '"debug-token"' \
  --execute \
  --yes
```

## 4. 운영 절차

1. 삭제하려는 조건을 Logs Insights나 `filter-log-events`로 먼저 검증합니다.
2. 스크립트를 dry-run으로 실행해 삭제 대상 로그 스트림 목록을 확인합니다.
3. 로그 스트림 단위 삭제가 허용되는지 서비스 담당자와 확인합니다.
4. 필요하면 로그를 S3로 export하거나 쿼리 결과를 별도 보관합니다.
5. `--execute`로 삭제합니다.
6. 삭제 후 같은 조건으로 다시 dry-run을 실행해 매칭 스트림이 남아 있는지 확인합니다.

## 5. 필요한 IAM 권한

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:FilterLogEvents",
        "logs:DeleteLogStream",
        "logs:DescribeLogStreams"
      ],
      "Resource": "*"
    }
  ]
}
```

운영 환경에서는 `Resource`를 대상 로그 그룹 ARN으로 제한하는 것을 권장합니다.

## 6. 주의사항

- 로그 스트림을 삭제하면 복구할 수 없습니다.
- Lambda 로그 그룹은 실행 환경별 로그 스트림이 생성되므로, 한 스트림 안에 정상 로그와 삭제 대상 로그가 함께 있을 수 있습니다.
- 감사, 보안, 장애 분석 용도의 로그는 삭제 전에 보존 정책과 컴플라이언스 요구사항을 확인해야 합니다.
- 단순 비용 절감 목적이라면 개별 삭제보다 로그 그룹 retention 조정이 더 안전합니다.
