# ELB 로드밸런서 선택과 운영 기준

## 1. 개요

Elastic Load Balancing(ELB)은 들어오는 트래픽을 여러 Target(EC2, IP, Container, Lambda 등)으로 분산하고, Health Check를 통해 정상 Target에만 요청을 보내는 AWS 관리형 로드밸런서 서비스다.

ELB는 하나의 제품이 아니라 여러 타입의 로드밸런서 묶음이다. 운영 설계에서 가장 먼저 결정해야 하는 것은 “어떤 ELB 타입을 쓸 것인가”다.

| 타입 | 계층 | 주 용도 | 신규 설계 권장도 |
|---|---|---|---|
| Application Load Balancer(ALB) | L7 HTTP/HTTPS/gRPC | 웹/API, Host/Path/Header 기반 라우팅, WAF 연동 | 높음 |
| Network Load Balancer(NLB) | L4 TCP/UDP/TLS/QUIC | 고성능 TCP/UDP, 고정 IP, PrivateLink, source IP 보존 | 높음 |
| Gateway Load Balancer(GWLB) | L3 Gateway + GENEVE | 방화벽/IDS/IPS 같은 네트워크 어플라이언스 삽입 | 특정 목적 |
| Classic Load Balancer(CLB) | 이전 세대 | legacy 환경 유지 | 신규 사용 비권장 |

기존 CLB는 현재 세대 로드밸런서(ALB/NLB/GWLB)로 이전하는 것이 기본 방향이다.

---

## 2. 설명

### 2.1 ELB 타입 선택 기준

| 요구사항 | 권장 타입 | 이유 |
|---|---|---|
| HTTP path 기반 라우팅 | ALB | `/api`, `/admin` 등 URL path 조건 지원 |
| 여러 도메인을 하나의 LB에서 처리 | ALB | Host header 기반 listener rule 지원 |
| HTTP header/query/method/source IP 조건 라우팅 | ALB | L7 request field 기반 rule 지원 |
| WAF 적용 | ALB | AWS WAF 직접 연결 가능 |
| OIDC/Cognito 인증을 LB에서 처리 | ALB | authenticate action 지원 |
| gRPC 서비스 | ALB | HTTP/2/gRPC target group 지원 |
| 고정 IP 또는 EIP 필요 | NLB | AZ별 static IP/EIP 지원 |
| TCP/UDP/TLS/QUIC 처리 | NLB | L4 프로토콜 처리 |
| PrivateLink Provider | NLB | Endpoint Service 뒤에 NLB 사용 |
| 원본 client IP 보존이 중요 | NLB | target type/protocol 조건에 따라 source IP 보존 |
| 방화벽/보안 장비를 투명 삽입 | GWLB | GENEVE 기반 appliance fleet 연결 |
| 기존 CLB 유지 | CLB | legacy 호환 목적만 |

실무 기준:

| 서비스 형태 | 기본 선택 |
|---|---|
| 일반 웹/API | ALB |
| Public REST API + WAF | ALB |
| 내부 HTTP microservice | ALB 또는 NLB. L7 라우팅 필요하면 ALB |
| TCP DB proxy, MQTT, custom TCP | NLB |
| UDP 서비스 | NLB |
| 온프레미스/DX/TGW 경유 L4 서비스 | NLB |
| 중앙 보안 VPC에서 트래픽 검사 | GWLB |

### 2.2 ALB 핵심 구성

ALB는 Listener, Listener Rule, Target Group으로 구성된다.

| 구성 | 역할 |
|---|---|
| Listener | client 연결을 받는 protocol/port. 예: HTTPS 443 |
| Listener Rule | Host/Path/Header 등 조건과 action 정의 |
| Action | forward, redirect, fixed-response, authenticate |
| Target Group | 요청을 받을 EC2/IP/Lambda 대상 묶음 |
| Health Check | Target Group 단위 정상성 판단 |

ALB는 listener rule을 priority 순서로 평가한다. 조건이 일치하면 해당 action을 수행하고, 일치하는 rule이 없으면 default rule을 사용한다.

### 2.3 NLB 핵심 구성

NLB는 L4 연결 단위로 target을 선택한다.

| 구성 | 역할 |
|---|---|
| Listener | TCP/UDP/TLS/QUIC port 수신 |
| Target Group | instance, ip, alb target 등록 |
| Flow hash | TCP/UDP flow를 특정 target에 매핑 |
| Cross-zone Load Balancing | AZ 간 target으로 분산 여부 제어 |
| Static IP/EIP | AZ별 고정 진입 IP 제공 |
| Security Group | NLB 생성 시 연결한 경우 client ingress 제어 가능 |

NLB는 HTTP path를 해석하지 않는다. URL 기반 라우팅이 필요하면 ALB를 사용한다.

### 2.4 GWLB 핵심 구성

GWLB는 트래픽을 보안 장비 fleet으로 전달하기 위한 로드밸런서다.

| 구성 | 역할 |
|---|---|
| GWLB | 트래픽을 appliance target group으로 분산 |
| GWLB Endpoint | VPC route table에서 next hop처럼 사용 |
| GENEVE | appliance와 GWLB 사이 캡슐화 |
| Appliance Target | 방화벽/IDS/IPS/Proxy 장비 |

GWLB는 일반 웹 서비스 앞단 로드밸런서가 아니라, 트래픽 검사 경로를 VPC routing에 삽입하는 용도다.

### 2.5 Target Group 설계

Target Group은 배포와 장애 격리의 단위다. 하나의 Target Group에 너무 많은 역할을 섞으면 health check와 배포 제어가 어려워진다.

| 설계 기준 | 권장 |
|---|---|
| 서비스별 분리 | app/api/admin 등 서비스 단위 Target Group 분리 |
| 포트별 분리 | 같은 인스턴스라도 포트가 다르면 Target Group 분리 |
| Health Check 별도 경로 | `/health` 또는 `/ready`를 app endpoint와 분리 |
| 배포 단위 분리 | Blue/Green, Canary는 Target Group을 분리해 전환 |
| ASG 연동 | ASG가 Target Group에 자동 등록/해제하도록 구성 |

Target type 선택:

| Target type | 사용 대상 | 주의점 |
|---|---|---|
| `instance` | EC2 instance ID 등록 | target port는 instance port |
| `ip` | Pod, 온프레미스, 다른 VPC IP | IP 관리와 SG/NACL 확인 필요 |
| `lambda` | ALB → Lambda | HTTP 요청/응답 변환 구조 이해 필요 |
| `alb` | NLB → ALB | 고정 IP/NLB PrivateLink + ALB L7 조합 |

### 2.6 Health Check Best Practice

Health Check는 “프로세스가 떠 있음”이 아니라 “트래픽을 받을 준비가 됨”을 확인해야 한다.

| 항목 | 권장 |
|---|---|
| Path | `/health`, `/ready`처럼 가벼운 endpoint |
| 의존성 | DB 전체 쿼리 같은 무거운 검사 지양 |
| 응답 코드 | ALB는 명시 matcher 사용. 예: `200-399` |
| Timeout | 애플리케이션 p95보다 짧게, 네트워크 일시 지연 고려 |
| Interval | 과도하게 짧게 잡지 않음 |
| Fail threshold | 일시 지연으로 target 제거되지 않도록 조정 |
| Success threshold | 복구 직후 충분히 안정화된 뒤 투입 |

ALB는 Target Group에 등록된 모든 target이 동시에 unhealthy이면 fail-open 방식으로 모든 target에 트래픽을 보낼 수 있다. 따라서 health check endpoint 장애가 전체 서비스 장애로 확대되지 않도록 endpoint 자체를 단순하고 안정적으로 유지한다.

### 2.7 Access Log와 보관

ALB/NLB Access Log는 기본 비활성화다. 운영 서비스는 S3에 Access Log를 켜고 Athena/CloudWatch Logs/SIEM으로 분석할 수 있게 만든다.

| 로그 | 저장 위치 | 활용 |
|---|---|---|
| ALB Access Log | S3 | client IP, request path, latency, status code 분석 |
| NLB Access Log | S3 | TLS listener 연결, client/target 정보 분석 |
| Health Check Log | S3 | target health check 실패 원인 추적 |
| VPC Flow Logs | S3/CloudWatch Logs | NLB/Target ENI 경로와 REJECT 분석 |

Access Log는 요청 단위 상세 정보가 남으므로 개인정보/토큰이 URL query string에 들어가지 않도록 애플리케이션 설계를 함께 점검한다.

### 2.8 Terraform 예시: ALB 기본 구성

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  required_version = ">= 1.6"
}

variable "vpc_id" {
  type = string
}

variable "public_subnet_ids" {
  type = list(string)
}

resource "aws_security_group" "prod_alb_sg" {
  name        = "prod-alb-sg"
  description = "Allow HTTPS traffic to production ALB"
  vpc_id      = var.vpc_id

  tags = {
    Name        = "prod-alb-sg"
    Environment = "prod"
    Team        = "<TEAM_NAME>"
    ManagedBy   = "terraform"
  }
}

resource "aws_vpc_security_group_ingress_rule" "prod_alb_https" {
  security_group_id = aws_security_group.prod_alb_sg.id
  description       = "Allow HTTPS from internet"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = "0.0.0.0/0"
}

resource "aws_vpc_security_group_egress_rule" "prod_alb_egress" {
  security_group_id = aws_security_group.prod_alb_sg.id
  description       = "Allow outbound to targets"
  ip_protocol       = "-1"
  cidr_ipv4         = "0.0.0.0/0"
}

resource "aws_lb" "prod_alb" {
  name               = "prod-app-alb"
  load_balancer_type = "application"
  internal           = false
  subnets            = var.public_subnet_ids
  security_groups    = [aws_security_group.prod_alb_sg.id]

  enable_deletion_protection = true

  access_logs {
    bucket  = "<ALB_LOG_BUCKET_NAME>"
    prefix  = "alb/prod-app"
    enabled = true
  }

  tags = {
    Name        = "prod-app-alb"
    Environment = "prod"
    Team        = "<TEAM_NAME>"
    ManagedBy   = "terraform"
  }
}

resource "aws_lb_target_group" "prod_app" {
  name        = "prod-app-tg"
  port        = 8080
  protocol    = "HTTP"
  vpc_id      = var.vpc_id
  target_type = "instance"

  health_check {
    enabled             = true
    protocol            = "HTTP"
    path                = "/health"
    matcher             = "200-399"
    interval            = 30
    timeout             = 5
    healthy_threshold   = 3
    unhealthy_threshold = 2
  }

  tags = {
    Name        = "prod-app-tg"
    Environment = "prod"
    Team        = "<TEAM_NAME>"
    ManagedBy   = "terraform"
  }
}

resource "aws_lb_listener" "prod_https" {
  load_balancer_arn = aws_lb.prod_alb.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = "<ACM_CERTIFICATE_ARN>"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.prod_app.arn
  }
}
```

### 2.9 Terraform 예시: Host/Path 기반 라우팅

```hcl
resource "aws_lb_listener_rule" "prod_api" {
  listener_arn = aws_lb_listener.prod_https.arn
  priority     = 10

  condition {
    host_header {
      values = ["api.example.com"]
    }
  }

  condition {
    path_pattern {
      values = ["/v1/*", "/v2/*"]
    }
  }

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.prod_app.arn
  }
}

resource "aws_lb_listener_rule" "prod_redirect_http_to_https" {
  listener_arn = "<HTTP_LISTENER_ARN>"
  priority     = 1

  condition {
    path_pattern {
      values = ["/*"]
    }
  }

  action {
    type = "redirect"

    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }
}
```

### 2.10 운영 확인 AWS CLI

```bash
aws elbv2 describe-load-balancers \
  --region ap-northeast-2 \
  --output json
```

```bash
aws elbv2 describe-target-groups \
  --load-balancer-arn <LOAD_BALANCER_ARN> \
  --region ap-northeast-2 \
  --output json
```

```bash
aws elbv2 describe-target-health \
  --target-group-arn <TARGET_GROUP_ARN> \
  --region ap-northeast-2 \
  --output json
```

```bash
aws elbv2 describe-listeners \
  --load-balancer-arn <LOAD_BALANCER_ARN> \
  --region ap-northeast-2 \
  --output json
```

```bash
aws elbv2 describe-rules \
  --listener-arn <LISTENER_ARN> \
  --region ap-northeast-2 \
  --output json
```

---

## 3. 트러블슈팅

### 증상
- Target Group이 `unhealthy` 상태임

### 원인
- Health Check path/port/protocol 불일치
- Target Security Group에서 ALB/NLB source를 허용하지 않음
- 애플리케이션이 health endpoint에서 200 계열 응답을 주지 않음
- target이 load balancer enabled AZ 밖에 있음

### 해결 방법

```bash
aws elbv2 describe-target-health \
  --target-group-arn <TARGET_GROUP_ARN> \
  --region ap-northeast-2 \
  --output json
```

Reason code가 `Target.ResponseCodeMismatch`, `Target.Timeout`, `Target.NotInUse`, `Target.InvalidState` 중 무엇인지 먼저 확인한다.

---

### 증상
- ALB 502/504가 증가함

### 원인
- target application timeout
- target connection refused/reset
- ALB idle timeout과 backend keepalive 불일치
- target deregistration 중 트래픽 처리 실패

### 해결 방법

```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/ApplicationELB \
  --metric-name HTTPCode_Target_5XX_Count \
  --dimensions Name=LoadBalancer,Value=<ALB_FULL_NAME> \
  --start-time <START_TIME_UTC> \
  --end-time <END_TIME_UTC> \
  --period 60 \
  --statistics Sum \
  --region ap-northeast-2 \
  --output json
```

ALB Access Log에서 `target_status_code`, `target_processing_time`, `elb_status_code`를 같이 확인한다.

---

### 증상
- NLB는 healthy인데 client timeout이 발생함

### 원인
- NLB는 L4 health check만 통과하고 애플리케이션 내부 처리는 실패 중
- NACL/route/방화벽/응답 경로 문제
- TCP idle timeout과 client/backend keepalive 불일치
- cross-zone 설정과 AZ별 target 분포 불균형

### 해결 방법

```bash
aws elbv2 describe-target-health \
  --target-group-arn <TARGET_GROUP_ARN> \
  --region ap-northeast-2 \
  --output json
```

NLB 경로 장애는 VPC Flow Logs와 NLB CloudWatch metric을 함께 본다. NLB Security Group을 사용 중이면 `SecurityGroupBlockedFlowCount_Inbound`, `SecurityGroupBlockedFlowCount_Outbound`도 확인한다.

---

### 증상
- Listener rule이 의도한 Target Group으로 라우팅하지 않음

### 원인
- rule priority가 예상과 다름
- Host header/path pattern 조건이 실제 요청과 불일치
- default rule로 떨어짐

### 해결 방법

```bash
aws elbv2 describe-rules \
  --listener-arn <LISTENER_ARN> \
  --region ap-northeast-2 \
  --output json
```

우선순위가 낮은 숫자부터 평가된다. Host/path/header 조건은 실제 request와 access log 기준으로 검증한다.

---

## 4. 모니터링 및 알람

### 4.1 ALB 핵심 지표

| Metric | 의미 | 알람 기준 |
|---|---|---|
| `RequestCount` | 요청 수 | 트래픽 급증/급감 탐지 |
| `HTTPCode_ELB_5XX_Count` | ALB 자체 5XX | 0 초과 지속 시 확인 |
| `HTTPCode_Target_5XX_Count` | Target에서 반환한 5XX | 에러율 기준 알람 |
| `TargetResponseTime` | target 응답 시간 | p95/p99 지연 |
| `HealthyHostCount` | 정상 target 수 | 최소 정상 대수 미만 |
| `UnHealthyHostCount` | 비정상 target 수 | 0 초과 지속 |
| `TargetConnectionErrorCount` | target 연결 실패 | 증가 시 backend/network 확인 |

### 4.2 NLB 핵심 지표

| Metric | 의미 | 알람 기준 |
|---|---|---|
| `ActiveFlowCount` | 활성 flow 수 | 기준치 대비 급증 |
| `NewFlowCount` | 신규 flow 수 | connection storm 탐지 |
| `TCP_Client_Reset_Count` | client reset | client/network 문제 |
| `TCP_Target_Reset_Count` | target reset | backend reset 확인 |
| `TCP_ELB_Reset_Count` | NLB reset | idle timeout/연결 상태 확인 |
| `HealthyHostCount` | 정상 target 수 | 최소 정상 대수 미만 |
| `UnHealthyHostCount` | 비정상 target 수 | 0 초과 지속 |
| `SecurityGroupBlockedFlowCount_Inbound` | NLB SG inbound 차단 | 0 초과 지속 |

### 4.3 Terraform 알람 예시

```hcl
resource "aws_cloudwatch_metric_alarm" "prod_alb_target_5xx_rate" {
  alarm_name          = "prod-alb-target-5xx-rate"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 3
  threshold           = 5
  alarm_description   = "ALB target 5xx error rate is above 5 percent"
  alarm_actions       = [aws_sns_topic.ops_alert.arn]

  metric_query {
    id          = "e1"
    expression  = "IF(m2>0, (m1/m2)*100, 0)"
    label       = "Target5xxRate"
    return_data = true
  }

  metric_query {
    id = "m1"
    metric {
      namespace   = "AWS/ApplicationELB"
      metric_name = "HTTPCode_Target_5XX_Count"
      period      = 60
      stat        = "Sum"
      dimensions = {
        LoadBalancer = "<ALB_FULL_NAME>"
      }
    }
  }

  metric_query {
    id = "m2"
    metric {
      namespace   = "AWS/ApplicationELB"
      metric_name = "RequestCount"
      period      = 60
      stat        = "Sum"
      dimensions = {
        LoadBalancer = "<ALB_FULL_NAME>"
      }
    }
  }

  tags = {
    Name        = "prod-alb-target-5xx-rate"
    Environment = "prod"
    Team        = "<TEAM_NAME>"
    ManagedBy   = "terraform"
  }
}

resource "aws_cloudwatch_metric_alarm" "prod_alb_healthy_host_low" {
  alarm_name          = "prod-alb-healthy-host-low"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = 2
  metric_name         = "HealthyHostCount"
  namespace           = "AWS/ApplicationELB"
  period              = 60
  statistic           = "Minimum"
  threshold           = 2
  alarm_description   = "ALB healthy hosts below minimum capacity"
  alarm_actions       = [aws_sns_topic.ops_alert.arn]

  dimensions = {
    LoadBalancer = "<ALB_FULL_NAME>"
    TargetGroup  = "<TARGET_GROUP_FULL_NAME>"
  }

  tags = {
    Name        = "prod-alb-healthy-host-low"
    Environment = "prod"
    Team        = "<TEAM_NAME>"
    ManagedBy   = "terraform"
  }
}
```

---

## 5. TIP

- L7 라우팅, WAF, 인증, redirect가 필요하면 ALB를 기본 선택함.
- 고정 IP, TCP/UDP, PrivateLink, 원본 IP 보존이 중요하면 NLB를 선택함.
- 보안 장비 삽입이 목적이면 GWLB를 선택함. 일반 앱 트래픽 분산용으로 GWLB를 쓰지 않음.
- CLB는 신규 설계에서 제외하고 ALB/NLB로 이전 계획을 세움.
- Health Check endpoint는 가볍고 안정적으로 만든다. DB 전체 질의처럼 외부 의존성이 큰 검사는 readiness와 liveness 의미를 분리해 설계함.
- ALB/NLB Access Log는 운영 초기에 켠다. 장애가 난 뒤 켜면 과거 원인을 볼 수 없음.
- Target Group은 배포 단위이자 장애 격리 단위다. 서비스/포트/배포 전략별로 분리하는 것이 운영이 쉽다.
- 관련 문서:
  - [NLB Security Group Best Practice](./nlb-security-group-best-practice.md)
  - [NLB 포트 포워딩](./nlb-ec2-port-forwarding.md)
  - [DX → TGW → NLB → EC2 구간별 모니터링](./vpc-flow-logs-path-monitoring.md)
  - [CodeDeploy 로드밸런서 트래픽 제어](../platform/aws-codedeploy.md)
  - [공식 문서 - Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html)
  - [공식 문서 - Application Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)
  - [공식 문서 - Network Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)
  - [공식 문서 - Gateway Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html)
