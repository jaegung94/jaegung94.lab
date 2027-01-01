# AWS 수집용 내부 NLB와 프록시

기존 VPC의 세 AZ에 내부 NLB를 배치하고, 수집 호스트 SG에서 온 TLS 443 연결을 ACM 인증서로 종료한다. NLB는 연결 단위로 건강한 NGINX 인스턴스에 분산한다. NGINX는 로그와 OTLP/HTTP 쓰기 경로를 구분하고 단일 테넌트 `platform`을 지정한다. 조회와 관리 경로는 별도 내부 주소에서 운영한다. [AWS NLB 리스너](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-listeners.html)

1. 같은 VPC에 AZ별 private subnet 하나, 수집 호스트 SG, 게이트웨이 SG, Route 53 private hosted zone과 수집 도메인을 포함하는 같은 리전의 ACM 인증서를 준비한다. 호스트에서 인증서 체인을 신뢰해야 한다. 수집 호스트의 egress로 게이트웨이 도메인의 TCP 443 접속을 허용한다.
2. 게이트웨이 SG를 적용한 기존 ASG에 NGINX를 설치한다. 시작 용량은 세 AZ에 각 1대이며, 한 AZ를 잃은 상태에서 피크 로그량을 받아내는지 측정한다. [ingest.conf](ingest.conf)를 각 호스트의 nginx http 컨텍스트에 넣고 DNS 주소를 실제 Loki distributor 및 OTLP/HTTP receiver의 private 서비스 주소로 바꾼다. `nginx -t` 후 reload한다. 백엔드의 SG는 게이트웨이 SG에서 오는 3100/4318 포트만 허용한다.
3. 이 디렉터리에 다음 형태의 `terraform.tfvars`를 준비한다. ASG의 target group 연결과 게이트웨이 SG의 8080 ingress는 이 Terraform에서 관리한다.

```hcl
region                      = "ap-northeast-2"
vpc_id                      = "<vpc-id>"
private_subnet_ids          = ["<subnet-a>", "<subnet-b>", "<subnet-c>"]
collector_security_group_id = "<enrolled-hosts-sg>"
gateway_security_group_id   = "<nginx-sg>"
gateway_asg_name            = "<existing-asg>"
certificate_arn             = "<acm-certificate-arn>"
private_zone_id             = "<zone-id>"
ingest_fqdn                 = "ingest.ops.internal"
```

4. AWS 작업 자격증명과 공유 Terraform state를 준비한 배포 환경에서 다음 순서로 실행한다. `apply`부터 과금되는 NLB와 DNS 레코드 등이 생성된다.

```sh
terraform init
terraform validate
terraform plan -out=gateway.plan
terraform apply gateway.plan
aws elbv2 describe-target-health --region ap-northeast-2 --target-group-arn "$(terraform output -raw target_group_arn)"
```

5. 세 AZ 타깃이 healthy가 된 뒤 허용된 수집 호스트에서 `curl -fsS https://ingest.ops.internal/ready`로 DNS와 TLS를 확인한다. 등록된 호스트의 로그 마커가 Grafana에서 검색되는지, 알려진 trace ID가 Tempo에 도착하는지 확인한다. `/ready`는 프록시 프로세스를 점검하므로 두 데이터 경로의 합성 검사를 별도로 유지한다.

이 예시는 한 조직의 신뢰된 EC2 수집기와 전용 SG를 가정한다. NLB와 NGINX 사이 및 NGINX와 백엔드 사이 구간은 VPC 내부 평문이다. 내부 암호화가 필요한 환경은 타깃 TLS와 게이트웨이-백엔드 TLS를 구성하고, 여러 팀에 데이터 격리가 필요하면 수집기 신원을 인증해 서버 측에서 테넌트를 매핑한다. 클라이언트가 보낸 테넌트 헤더는 프록시가 덮어쓴다.
