# Loki와 Tempo의 S3 저장소 및 복구

두 버킷에 Loki의 TSDB 인덱스·청크와 Tempo의 트레이스 블록을 각각 저장한다. 각 서비스의 EC2 인스턴스 프로파일에는 전용 버킷 목록 조회와 객체 읽기·쓰기·삭제 권한이 있다. Tempo는 객체 태그도 다룬다. 수집 대상 2,000대에는 이 프로파일을 배포할 필요가 없다. [Loki 저장소 권한](https://grafana.com/docs/loki/latest/configure/storage/) · [Tempo S3 권한](https://grafana.com/docs/tempo/latest/configuration/hosted-storage/s3/)

| 복구 수단 | 기본 설정 | 용도 |
| --- | --- | --- |
| 운영 버킷의 버전 | 비현재 버전 14일 보관. 애플리케이션은 이전 버전 영구 삭제 권한이 없음 | 최근에 삭제하거나 덮어쓴 객체의 이전 내용을 확인한다. |
| AWS Backup | 매일 16:00 UTC(다음 날 01:00 KST) 스냅샷 시작 예약, 전용 vault에 35일 보관 | 운영 버킷을 잃거나 여러 블록·인덱스가 동시에 손상됐을 때 같은 시점의 데이터 집합을 복원한다. |
| 실효 복구 시점 | 목표 간격 24시간. 버킷별 마지막 성공 복구 지점의 시각으로 측정 | 시작 대기, 대용량 버킷 스캔, 실패가 이어지면 실제 손실 구간은 24시간을 넘을 수 있다. |

운영 버킷에는 기본 SSE-S3 암호화, TLS 강제, 퍼블릭 액세스 차단, 객체 소유자 강제를 적용한다. AWS Backup은 같은 계정·리전의 vault에 설정된 KMS 키로 복구 지점을 암호화한다. 백엔드 EC2 역할에는 vault 접근 권한이 없다. 계정 탈취나 리전 상실까지 견뎌야 하면 별도 계정·리전 vault 복사와 키 권한 및 복원 훈련을 추가한다. 운영 중인 객체의 보관 기간은 Loki와 Tempo 컴팩터가 결정한다. S3 수명 주기는 이전 버전과 만료된 삭제 마커, 미완료 업로드를 정리한다. [S3 백업 동작과 비용](https://docs.aws.amazon.com/aws-backup/latest/devguide/s3-backups.html)

## 배치 순서

1. AWS CLI의 배포용 SSO 프로파일을 선택한다. 배포 역할에는 버킷·IAM 역할·인스턴스 프로파일·Backup 리소스 생성 및 백업 역할에 대한 `iam:PassRole` 권한이 필요하다. 복원 운영자는 별도 복구 역할을 AWS Backup에 전달할 수 있어야 한다. 관리형 백업·복원 역할은 다른 버킷에도 접근할 수 있는 AWS 정책을 사용하므로 이 역할을 전달할 수 있는 주체를 제한한다.
2. 대상 리전의 AWS Backup 설정에서 S3 지원과 활성화 상태를 확인한다. 이 모듈은 개별 버킷 ARN을 할당한다. 조직 단위 백업 계획과 중복 여부도 확인한다. 전용 버킷, 이전 버전, 복구 지점과 객체 탐색 요청에 비용이 든다.
3. 저장소 루트에서 다음 명령을 실행한다. 팀 운영에서는 이 Terraform 루트에 계정별 잠금·암호화 원격 state를 연결한다. 접두어와 리전은 운영 환경마다 선택한다.

```bash
export AWS_PROFILE=observability-admin
export TF_VAR_region=ap-northeast-2
export TF_VAR_prefix=obs-prod
aws sts get-caller-identity
aws backup describe-region-settings --region "$TF_VAR_region"
terraform -chdir=observability/01-architecture/aws init
terraform -chdir=observability/01-architecture/aws validate
terraform -chdir=observability/01-architecture/aws plan -out=store.plan
terraform -chdir=observability/01-architecture/aws show store.plan
```

4. 배포 환경에서 계획 검토가 끝나면 `terraform -chdir=observability/01-architecture/aws apply store.plan`으로 적용한다. `terraform -chdir=observability/01-architecture/aws output -json bucket_names`에서 서비스별 버킷 이름을 확인한다. `backend_instance_profiles`의 동명 프로파일을 각각 Loki와 Tempo 전용 EC2 그룹의 시작 템플릿에 연결한다. 기존 역할을 유지하는 그룹은 `backend_policy_arns`에서 해당 정책 하나를 연결한다. EC2의 IMDSv2로 임시 자격 증명을 공급하고 S3 게이트웨이 엔드포인트 또는 리전 S3 엔드포인트까지 HTTPS 경로를 마련한다.
5. Loki의 TSDB 스키마에 `object_store: s3`를 지정하고 S3 설정에 Loki 버킷과 리전을 넣는다. Tempo의 `storage.trace.backend`를 `s3`로 설정하고 `storage.trace.s3`에 Tempo 버킷, HTTPS 리전 엔드포인트, 리전을 넣는다. 테스트 로그·트레이스를 보낸 뒤 블록 flush/인덱스 업로드가 끝나면 S3 객체와 Grafana 과거 시간 범위 조회를 확인한다. EC2 인스턴스마다 논리적으로 역할이 분리되어 있어야 서로의 버킷에 접근할 수 없다.
6. 다음 예약 백업 완료 시 vault의 두 리소스 ARN에 대해 완료된 복구 지점을 각각 확인한다. 최초 전체 백업은 오래 걸릴 수 있다. 후속 백업도 버킷을 탐색하므로 객체 개수와 스캔 시간, S3 요청 비용을 기록한다. 운영 경보는 실패·만료 작업과 **버킷별 마지막 성공 복구 지점의 나이**를 함께 감시한다. 컴팩터가 다 지우기 전에도 누락된 신규 데이터가 있으면 S3만으로 복구할 수 없어, 아래 훈련에서 flush 후 데이터와 WAL 구간을 구분해 기록한다.

```bash
store_vault=$(terraform -chdir=observability/01-architecture/aws output -raw backup_vault_name)
aws backup list-recovery-points-by-backup-vault \
  --region "$TF_VAR_region" --backup-vault-name "$store_vault" \
  --query 'RecoveryPoints[].[ResourceArn,Status,CreationDate,CompletionDate,RecoveryPointArn]' \
  --output table
```

## 백엔드 설정에 넣을 값

다음 두 조각을 각 서비스 설정의 해당 위치에 병합한다. `AWS_REGION`에는 대상 리전을, `LOKI_BUCKET`과 `TEMPO_BUCKET`에는 출력된 버킷 이름을 넣는다. EC2 프로세스에서 `-config.expand-env=true`를 켜고 인스턴스 프로파일 자격 증명을 사용한다. Loki의 기존 스키마 이력을 유지하고 처음 배포할 때만 실험의 TSDB v13 스키마에서 시작한다. 아래 설정은 데이터 경로에 관한 부분이며, 여러 인스턴스가 같은 데이터를 서비스하려면 링과 WAL·쿼리 경로도 함께 구성한다.

```yaml
# Loki
common:
  storage:
    s3:
      region: ${AWS_REGION}
      bucketnames: ${LOKI_BUCKET}
```

```yaml
# Tempo
storage:
  trace:
    backend: s3
    s3:
      bucket: ${TEMPO_BUCKET}
      region: ${AWS_REGION}
      endpoint: s3.${AWS_REGION}.amazonaws.com
      insecure: false
```

## 삭제·손상 복구 훈련

1. 정기 훈련 때 시각·서비스·고유 문자열을 담은 로그와 추적 ID를 기록한다. 동일 시각의 Grafana 조회 결과를 저장하고 두 버킷의 백업이 성공한 뒤 복구를 시도한다. 버킷마다 복구 지점 시각이 다를 수 있으므로 양쪽이 모두 담고 있는 시간대를 고른다. 실사고에서는 쓰기·컴팩션 상태와 손상 발견 시각을 먼저 기록한다.
2. 단일 키의 우발 삭제는 S3 객체 버전 목록에서 삭제 마커 직전 버전을 확인한다. 덮어쓰기는 손상 직전 버전을 확인한다. 해당 버전을 격리 버킷에 복사해 읽기와 내용을 검증한다. 인덱스·블록 등 여러 키에 걸친 손상은 같은 백업의 전체 버킷 복원을 우선한다.
3. AWS Backup 콘솔에서 전용 vault를 선택하고 손상 **이전**의 완료된 복구 지점에서 `Restore entire bucket`을 고른다. 같은 리전의 빈 버전 관리 버킷을 대상으로 지정한다. 원본 버킷의 버전 관리, 퍼블릭 차단, SSE-S3, TLS 강제 정책을 복구 버킷에도 설정한다. BucketOwnerEnforced로 소유권을 관리하므로 ACL 복원은 끄고 암호화에는 SSE-S3를 선택한다. 복원 역할은 `terraform -chdir=observability/01-architecture/aws output -raw restore_role_arn`으로 확인한다. 복구 시점 조회를 재현할 때는 그 시점의 최신 버전을, 이전 버전 이력도 필요할 때는 모든 버전을 고른다. 원본과 같은 키가 이미 있으면 AWS Backup이 건너뛰므로 빈 버킷이 중요하다. 원래 버전 ID와 생성 시각은 재현되지 않는다. [AWS의 S3 복원 절차](https://docs.aws.amazon.com/aws-backup/latest/devguide/restoring-s3.html)
4. 작업 상태 `COMPLETED`와 복원 오류·누락을 확인한다. 복구 버킷만 읽을 수 있는 검증 역할로 격리된 Loki·Tempo 조회 경로를 연결하고, 라이브 수집·보관 만료·컴팩터는 격리한다. 사고 직전 복수 시간대의 Loki 인덱스 및 로그, Tempo 블록 및 trace ID를 조회한다. 검증 결과와 마지막 조회 가능 시각, 복원 및 조회 준비까지 걸린 시간을 티켓에 남긴다. 이 시각으로 실제 RPO와 RTO를 계산한다.
5. 운영 전환이 필요하면 복구 시점 이후 유입분과 WAL·큐를 별도로 보존하고 중복·누락 범위를 확인한 후 쓰기/컴팩션을 일시 멈춘다. 검증된 버킷으로 역할 권한·백엔드 설정·백업 대상 ARN을 함께 전환한다. 다시 수집을 열고 새 로그와 추적 ID 및 과거 데이터가 함께 조회되는지 확인한다. 훈련에서는 운영 경로를 유지하고 실습 버킷·보관 비용을 정리한다.

S3 스냅샷은 해당 버킷의 데이터 복구를 담당한다. EC2 WAL, 메트릭 저장소 데이터, Grafana DB·시크릿·설정은 각 컴포넌트의 별도 복구 수단이 필요하다. 버킷 정책과 설정은 Terraform state 및 코드로 재구성한다.
