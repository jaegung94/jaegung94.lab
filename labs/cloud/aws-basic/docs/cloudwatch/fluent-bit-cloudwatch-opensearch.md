# Fluent Bit 로그 수집: CloudWatch Logs와 OpenSearch 전송

## 1. 개요

Fluent Bit은 EKS, ECS, EC2에서 로그를 수집해 여러 목적지로 전달하는 경량 로그 라우터다. AWS 환경에서는 보통 컨테이너 stdout/stderr와 노드 로그를 수집해 CloudWatch Logs로 보내거나, 검색·분석 목적의 Amazon OpenSearch Service로 직접 전송한다.

운영 기준은 아래처럼 나눈다.

| 목적 | 권장 목적지 | 이유 |
|---|---|---|
| 운영 로그 보관, 알람, Logs Insights | CloudWatch Logs | AWS 기본 통합, IAM/보관/알람 관리 단순 |
| 대량 검색, Kibana/OpenSearch Dashboard 분석 | OpenSearch | 색인 기반 검색과 대시보드에 적합 |
| 장기 보관·저비용 아카이브 | S3 또는 Firehose 경유 | 저장 비용과 lifecycle 관리 유리 |
| 보안 감사 로그 | CloudWatch Logs + S3 export 또는 Firehose | 변조 방지·보관 정책 분리 |

CloudWatch Logs와 OpenSearch를 둘 다 써야 한다면 Fluent Bit에서 output을 2개로 나눌 수 있다. 단, OpenSearch 장애가 Fluent Bit backpressure를 만들 수 있으므로 buffer, retry, storage 설정을 보수적으로 잡아야 함.

---

## 2. 설명

### 2.1 Fluent Bit 파이프라인 구조

```text
[INPUT: tail]
  /var/log/containers/*.log
        │
        ▼
[PARSER]
  CRI/containerd JSON 로그 파싱
        │
        ▼
[FILTER]
  kubernetes metadata 추가
  namespace/app label 기반 라우팅
        │
        ├── [OUTPUT] cloudwatch_logs
        └── [OUTPUT] opensearch
```

주요 구성 요소는 아래와 같다.

| 구성 | 역할 | 대표 설정 |
|---|---|---|
| `tail` input | 컨테이너 로그 파일 읽기 | `/var/log/containers/*.log` |
| parser | CRI/Docker 로그 구조 파싱 | `cri`, `docker` |
| `kubernetes` filter | Pod/Namespace/Label metadata 추가 | `Kube_Tag_Prefix`, `Merge_Log` |
| CloudWatch output | CloudWatch Logs로 전송 | `cloudwatch_logs` |
| OpenSearch output | OpenSearch bulk API로 전송 | `opensearch` |
| storage | 전송 지연 시 disk buffer 사용 | `storage.path`, `storage.type filesystem` |

### 2.2 CloudWatch Logs vs OpenSearch 직접 전송

| 항목 | CloudWatch Logs | OpenSearch 직접 전송 |
|---|---|---|
| 인증 | IAM SigV4 | IAM SigV4 또는 basic auth |
| 권한 | `logs:CreateLogStream`, `logs:PutLogEvents` | `es:ESHttp*` 또는 Serverless `aoss:*` |
| 검색 | Logs Insights | OpenSearch Query DSL/Dashboard |
| 보관 | Log group retention | Index lifecycle/ISM |
| 장애 영향 | AWS 관리형 ingest 경로 | domain capacity, bulk rejection 영향 큼 |
| 비용 관리 | ingest + storage + query | instance/OCU + storage + indexing |
| 추천 | 기본 운영 로그 | 검색/분석 요구가 명확한 로그 |

OpenSearch를 “로그 저장소”로 바로 쓰면 색인 비용과 shard 관리가 운영 이슈가 된다. 모든 로그를 OpenSearch로 보내기보다 namespace, label, log level 기준으로 필요한 로그만 보내는 구성이 안정적이다.

### 2.3 IAM 권한 설계

EKS에서는 IRSA(IAM Roles for Service Accounts)로 Fluent Bit ServiceAccount에 최소 권한을 부여한다.

CloudWatch Logs 전송 권한:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowFluentBitWriteCloudWatchLogs",
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:DescribeLogStreams",
        "logs:PutLogEvents",
        "logs:PutRetentionPolicy"
      ],
      "Resource": [
        "arn:aws:logs:ap-northeast-2:123456789012:log-group:/aws/eks/<CLUSTER_NAME>/*"
      ]
    }
  ]
}
```

OpenSearch Service domain 전송 권한:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowFluentBitWriteOpenSearch",
      "Effect": "Allow",
      "Action": [
        "es:ESHttpPost",
        "es:ESHttpPut"
      ],
      "Resource": "arn:aws:es:ap-northeast-2:123456789012:domain/<DOMAIN_NAME>/*"
    }
  ]
}
```

OpenSearch Serverless로 전송할 때는 `AWS_Service_Name aoss`를 사용하고, data access policy에 `aoss:CreateIndex`, `aoss:UpdateIndex`, `aoss:WriteDocument`를 허용한다.

### 2.4 CloudWatch Logs 전송 ConfigMap

아래 예시는 EKS 노드의 `/var/log/containers/*.log`를 수집해 namespace별 CloudWatch log stream으로 전송한다.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: amazon-cloudwatch
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: fluent-bit
  namespace: amazon-cloudwatch
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::123456789012:role/<FLUENT_BIT_IRSA_ROLE_NAME>
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: fluent-bit-config
  namespace: amazon-cloudwatch
data:
  fluent-bit.conf: |
    [SERVICE]
        Flush                     5
        Grace                     30
        Log_Level                 info
        Daemon                    Off
        Parsers_File              parsers.conf
        HTTP_Server               On
        HTTP_Listen               0.0.0.0
        HTTP_Port                 2020
        storage.path              /var/fluent-bit/state
        storage.sync              normal
        storage.checksum          off
        storage.backlog.mem_limit 50M

    @INCLUDE application-log.conf

  application-log.conf: |
    [INPUT]
        Name              tail
        Tag               application.*
        Path              /var/log/containers/*.log
        Exclude_Path      /var/log/containers/fluent-bit*
        Parser            cri
        DB                /var/fluent-bit/state/flb_container.db
        Mem_Buf_Limit     50MB
        Skip_Long_Lines   On
        Refresh_Interval  10
        storage.type      filesystem

    [FILTER]
        Name                kubernetes
        Match               application.*
        Kube_Tag_Prefix     application.var.log.containers.
        Merge_Log           On
        Keep_Log            Off
        K8S-Logging.Parser  On
        K8S-Logging.Exclude Off

    [OUTPUT]
        Name                cloudwatch_logs
        Match               application.*
        Region              ap-northeast-2
        Log_Group_Name      /aws/eks/<CLUSTER_NAME>/application
        Log_Stream_Template $kubernetes['namespace_name'].$kubernetes['pod_name'].$kubernetes['container_name']
        Log_Stream_Prefix   fallback-
        Auto_Create_Group   On
        Log_Retention_Days  30
        Retry_Limit         10

  parsers.conf: |
    [PARSER]
        Name        cri
        Format      regex
        Regex       ^(?<time>[^ ]+) (?<stream>stdout|stderr) (?<logtag>[^ ]*) (?<log>.*)$
        Time_Key    time
        Time_Format %Y-%m-%dT%H:%M:%S.%L%z
```

### 2.5 OpenSearch 직접 전송 ConfigMap

아래 예시는 `logging=opensearch` label이 있는 Pod 로그만 OpenSearch로 전송한다. 전체 로그를 무조건 OpenSearch로 보내면 색인 비용과 장애 반경이 커지므로 label 기반 라우팅을 기본으로 둔다.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fluent-bit-opensearch-config
  namespace: amazon-cloudwatch
data:
  fluent-bit.conf: |
    [SERVICE]
        Flush                     5
        Grace                     30
        Log_Level                 info
        Daemon                    Off
        Parsers_File              parsers.conf
        HTTP_Server               On
        HTTP_Listen               0.0.0.0
        HTTP_Port                 2020
        storage.path              /var/fluent-bit/state
        storage.sync              normal
        storage.backlog.mem_limit 100M

    @INCLUDE opensearch-log.conf

  opensearch-log.conf: |
    [INPUT]
        Name              tail
        Tag               app.*
        Path              /var/log/containers/*.log
        Parser            cri
        DB                /var/fluent-bit/state/flb_opensearch.db
        Mem_Buf_Limit     100MB
        Skip_Long_Lines   On
        Refresh_Interval  10
        storage.type      filesystem

    [FILTER]
        Name                kubernetes
        Match               app.*
        Kube_Tag_Prefix     app.var.log.containers.
        Merge_Log           On
        Keep_Log            Off
        K8S-Logging.Parser  On
        K8S-Logging.Exclude Off

    [FILTER]
        Name    grep
        Match   app.*
        Regex   $kubernetes['labels']['logging'] ^opensearch$

    [OUTPUT]
        Name               opensearch
        Match              app.*
        Host               <OPENSEARCH_DOMAIN_ENDPOINT>
        Port               443
        AWS_Auth           On
        AWS_Region         ap-northeast-2
        AWS_Service_Name   es
        TLS                On
        Index              eks-application
        Logstash_Format    On
        Logstash_Prefix    eks-application
        Suppress_Type_Name On
        Retry_Limit        5

  parsers.conf: |
    [PARSER]
        Name        cri
        Format      regex
        Regex       ^(?<time>[^ ]+) (?<stream>stdout|stderr) (?<logtag>[^ ]*) (?<log>.*)$
        Time_Key    time
        Time_Format %Y-%m-%dT%H:%M:%S.%L%z
```

OpenSearch Serverless는 아래처럼 service name을 바꾼다.

```text
AWS_Service_Name aoss
```

### 2.6 CloudWatch와 OpenSearch 동시 전송

운영 로그는 CloudWatch Logs에 전체 저장하고, 검색이 필요한 일부 로그만 OpenSearch로 복제하는 구성이 일반적이다.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fluent-bit-dual-output-config
  namespace: amazon-cloudwatch
data:
  outputs.conf: |
    [OUTPUT]
        Name                cloudwatch_logs
        Match               application.*
        Region              ap-northeast-2
        Log_Group_Name      /aws/eks/<CLUSTER_NAME>/application
        Log_Stream_Template $kubernetes['namespace_name'].$kubernetes['pod_name'].$kubernetes['container_name']
        Log_Stream_Prefix   fallback-
        Auto_Create_Group   On
        Log_Retention_Days  30
        Retry_Limit         10

    [OUTPUT]
        Name               opensearch
        Match              application.*
        Host               <OPENSEARCH_DOMAIN_ENDPOINT>
        Port               443
        AWS_Auth           On
        AWS_Region         ap-northeast-2
        AWS_Service_Name   es
        TLS                On
        Logstash_Format    On
        Logstash_Prefix    eks-application
        Suppress_Type_Name On
        Retry_Limit        5
```

동시 전송은 output 하나가 느려질 때 전체 파이프라인에 영향을 줄 수 있다. OpenSearch 장애를 자주 겪는 환경은 CloudWatch Logs → Subscription Filter → Kinesis Data Firehose → OpenSearch 패턴도 검토한다.

### 2.7 DaemonSet 예시

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: fluent-bit
  namespace: amazon-cloudwatch
  labels:
    app: fluent-bit
spec:
  selector:
    matchLabels:
      app: fluent-bit
  template:
    metadata:
      labels:
        app: fluent-bit
    spec:
      serviceAccountName: fluent-bit
      terminationGracePeriodSeconds: 30
      containers:
        - name: fluent-bit
          image: public.ecr.aws/aws-observability/aws-for-fluent-bit:stable
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 2020
              name: http-metrics
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              cpu: 500m
              memory: 512Mi
          volumeMounts:
            - name: varlog
              mountPath: /var/log
              readOnly: true
            - name: varlibdockercontainers
              mountPath: /var/lib/docker/containers
              readOnly: true
            - name: fluent-bit-state
              mountPath: /var/fluent-bit/state
            - name: fluent-bit-config
              mountPath: /fluent-bit/etc
      volumes:
        - name: varlog
          hostPath:
            path: /var/log
        - name: varlibdockercontainers
          hostPath:
            path: /var/lib/docker/containers
        - name: fluent-bit-state
          hostPath:
            path: /var/fluent-bit/state
            type: DirectoryOrCreate
        - name: fluent-bit-config
          configMap:
            name: fluent-bit-config
```

AWS for Fluent Bit 2.x 이미지는 Amazon Linux 2 기반이며 AL2 수명 주기와 함께 업데이트 정책이 끝나는 방향이다. 신규 구성은 3.x 계열 또는 `stable` tag 정책을 검토한다. 운영에서는 digest pinning 또는 명시 버전 tag를 사용한다.

### 2.8 배포 및 검증 명령

```bash
kubectl apply -f fluent-bit-namespace.yaml
kubectl apply -f fluent-bit-rbac.yaml
kubectl apply -f fluent-bit-config.yaml
kubectl apply -f fluent-bit-daemonset.yaml
```

```bash
kubectl get pod -n amazon-cloudwatch -l app=fluent-bit
kubectl logs -n amazon-cloudwatch -l app=fluent-bit --tail=100
kubectl port-forward -n amazon-cloudwatch ds/fluent-bit 2020:2020
curl -s http://127.0.0.1:2020/api/v1/metrics/prometheus
```

CloudWatch Logs 확인:

```bash
aws logs describe-log-groups \
  --log-group-name-prefix /aws/eks/<CLUSTER_NAME>/application \
  --region ap-northeast-2 \
  --output json

aws logs describe-log-streams \
  --log-group-name /aws/eks/<CLUSTER_NAME>/application \
  --order-by LastEventTime \
  --descending \
  --max-items 10 \
  --region ap-northeast-2 \
  --output json
```

OpenSearch 확인:

```bash
# IAM 인증이 걸린 domain은 SigV4 서명 가능한 클라이언트 또는 OpenSearch Dashboards Dev Tools에서 확인한다.
curl -s -X GET "https://<OPENSEARCH_DOMAIN_ENDPOINT>/_cat/indices/eks-application*?v"
```

---

## 3. 트러블슈팅

### 증상
- CloudWatch Logs에 log group 또는 log stream이 생성되지 않음

### 원인
- IRSA 권한 부족
- Fluent Bit output plugin이 `cloudwatch`/`cloudwatch_logs` 혼용됨
- region 또는 log group name 오타

### 해결 방법

```bash
kubectl logs -n amazon-cloudwatch -l app=fluent-bit --tail=200
kubectl describe serviceaccount fluent-bit -n amazon-cloudwatch

aws sts get-caller-identity \
  --region ap-northeast-2 \
  --output json
```

CloudWatch output은 신규 C plugin 기준 `Name cloudwatch_logs`를 사용한다. 권한에는 최소 `logs:CreateLogStream`, `logs:PutLogEvents`가 필요하다.

---

### 증상
- OpenSearch output에서 `403`, `SignatureDoesNotMatch`, `security_exception` 발생

### 원인
- IRSA role에 OpenSearch domain 권한이 없음
- domain access policy 또는 fine-grained access control에서 role 미허용
- `AWS_Region`, `AWS_Service_Name` 설정 오류

### 해결 방법

```bash
kubectl logs -n amazon-cloudwatch -l app=fluent-bit --tail=200 | grep -i opensearch
```

OpenSearch Service domain은 `AWS_Service_Name es`, OpenSearch Serverless는 `AWS_Service_Name aoss`를 사용한다.

---

### 증상
- Fluent Bit 메모리 사용량이 계속 증가하거나 Pod가 OOMKilled 됨

### 원인
- 출력 목적지 장애로 chunk가 쌓임
- `Mem_Buf_Limit` 또는 filesystem buffer 미설정
- OpenSearch bulk rejection으로 retry가 누적됨

### 해결 방법

```bash
kubectl top pod -n amazon-cloudwatch -l app=fluent-bit
kubectl logs -n amazon-cloudwatch -l app=fluent-bit --tail=200 | grep -E 'retry|failed|backpressure|chunk'
```

`storage.type filesystem`, `storage.path`, `Mem_Buf_Limit`, `Retry_Limit`를 명시한다. OpenSearch bulk rejection이면 OpenSearch data node/OCU 용량, shard 수, index rollover 정책을 같이 조정한다.

---

### 증상
- Java stack trace가 여러 이벤트로 쪼개짐

### 원인
- multiline parser 미설정
- CRI 로그 parser는 한 줄 단위 로그를 기본 처리함

### 해결 방법

```bash
kubectl logs -n amazon-cloudwatch -l app=fluent-bit --tail=100
```

애플리케이션 언어별 multiline parser를 별도 정의한다. 공통 운영 기준은 가능하면 애플리케이션 로그를 JSON single-line으로 출력하는 것이다.

---

## 4. 모니터링 및 알람

### 4.1 Fluent Bit HTTP metric

Fluent Bit HTTP server를 켜면 `/api/v1/metrics/prometheus`에서 input/output plugin 지표를 확인할 수 있다.

```bash
kubectl port-forward -n amazon-cloudwatch ds/fluent-bit 2020:2020
curl -s http://127.0.0.1:2020/api/v1/metrics/prometheus | grep fluentbit
```

중요 지표:

| 지표 | 의미 | 알람 기준 |
|---|---|---|
| output retry 증가 | 목적지 전송 실패 후 재시도 | 지속 증가 시 목적지 장애 |
| output error 증가 | 전송 실패 | 0 초과 지속 |
| input bytes 급증 | 로그 폭증 | 비용/성능 영향 |
| storage backlog 증가 | 목적지 지연으로 buffer 누적 | 디스크 사용량과 함께 확인 |

### 4.2 CloudWatch Logs 비용/지연 확인

```bash
aws logs describe-log-groups \
  --log-group-name-prefix /aws/eks/<CLUSTER_NAME> \
  --region ap-northeast-2 \
  --output json
```

CloudWatch Logs로 모든 로그를 보내면 ingestion 비용이 커진다. namespace, container, log level 기준 exclude/filter 정책을 둔다.

### 4.3 OpenSearch 상태 확인

```bash
# IAM 인증이 걸린 domain은 SigV4 서명 가능한 클라이언트 또는 OpenSearch Dashboards Dev Tools에서 확인한다.
curl -s -X GET "https://<OPENSEARCH_DOMAIN_ENDPOINT>/_cluster/health?pretty"
curl -s -X GET "https://<OPENSEARCH_DOMAIN_ENDPOINT>/_cat/thread_pool/write?v"
curl -s -X GET "https://<OPENSEARCH_DOMAIN_ENDPOINT>/_cat/indices/eks-application*?v"
```

OpenSearch bulk rejection, write queue 증가, index shard 과다, disk pressure는 Fluent Bit retry 증가로 이어진다.

### 4.4 Fluent Bit 에러 로그 알람

Fluent Bit 자체 로그를 CloudWatch Logs에 보내는 경우, error/retry/backpressure 패턴을 metric filter로 변환해 알람을 둔다.

```hcl
resource "aws_cloudwatch_log_metric_filter" "prod_fluent_bit_error" {
  name           = "prod-fluent-bit-error"
  log_group_name = "/aws/eks/<CLUSTER_NAME>/application"
  pattern        = "\"[error]\" \"fluent-bit\""

  metric_transformation {
    name      = "FluentBitErrorCount"
    namespace = "EKS/FluentBit"
    value     = "1"
  }
}

resource "aws_cloudwatch_metric_alarm" "prod_fluent_bit_error" {
  alarm_name          = "prod-fluent-bit-error"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = aws_cloudwatch_log_metric_filter.prod_fluent_bit_error.metric_transformation[0].name
  namespace           = "EKS/FluentBit"
  period              = 60
  statistic           = "Sum"
  threshold           = 0
  alarm_description   = "Fluent Bit error logs detected"
  alarm_actions       = [aws_sns_topic.ops_alert.arn]

  tags = {
    Name        = "prod-fluent-bit-error"
    Environment = "prod"
    Team        = "<TEAM_NAME>"
    ManagedBy   = "terraform"
  }
}
```

---

## 5. TIP

- 기본 운영 로그는 CloudWatch Logs로 보내고, OpenSearch는 검색/대시보드가 필요한 로그만 선별 전송함.
- CloudWatch Logs output은 `cloudwatch_logs`를 기준으로 작성함. 기존 `cloudwatch` Golang plugin과 설정명이 다를 수 있음.
- OpenSearch Service는 `AWS_Service_Name es`, OpenSearch Serverless는 `AWS_Service_Name aoss` 사용.
- OpenSearch에 전체 cluster 로그를 직접 보내면 비용과 장애 반경이 커짐. label/namespace 기반 필터링을 기본으로 둠.
- Fluent Bit 자체 로그 레벨을 `info`로 오래 두면 수집 비용이 증가할 수 있음. 안정화 후 `warn` 또는 `error`를 검토함.
- 운영에서는 `public.ecr.aws/aws-observability/aws-for-fluent-bit:latest`보다 명시 버전 또는 digest pinning 사용.
- 관련 공식 문서:
  - [AWS - Set up Fluent Bit as a DaemonSet to send logs to CloudWatch Logs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Container-Insights-setup-logs-FluentBit.html)
  - [Fluent Bit - Amazon CloudWatch output](https://docs.fluentbit.io/manual/data-pipeline/outputs/cloudwatch)
  - [Fluent Bit - OpenSearch output](https://docs.fluentbit.io/manual/data-pipeline/outputs/opensearch)
  - [AWS for Fluent Bit Docker Image](https://github.com/aws/aws-for-fluent-bit)
