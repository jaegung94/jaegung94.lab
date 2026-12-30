mock_provider "aws" {
  mock_data "aws_availability_zones" {
    defaults = { names = ["ap-northeast-2a", "ap-northeast-2c"] }
  }
}

variables {
  flow_log_destination_arn = "arn:aws:s3:::example-dev-flow-logs"
  account_id               = "123456789012"
  azs                      = ["ap-northeast-2c", "ap-northeast-2a"]
  client_cidr              = "203.0.113.10/32"
}

run "r01_vpc" {
  variables { step = 1 }
  assert {
    condition = (
      aws_vpc.this.cidr_block == "10.64.0.0/20" &&
      aws_vpc.this.enable_dns_support && aws_vpc.this.enable_dns_hostnames &&
      aws_default_security_group.this.vpc_id == output.vpc_id &&
      aws_flow_log.this.vpc_id == output.vpc_id && aws_flow_log.this.traffic_type == "ALL" &&
      length(output.network) == 0 && length(data.aws_availability_zones.available) == 0
    )
    error_message = "VPC 주소, DNS, 기본 보안 그룹과 초기 리소스 범위를 확인하세요."
  }
}

run "r02_addresses" {
  variables { step = 2 }
  assert {
    condition = (
      length(data.aws_availability_zones.available) == 1 && length(output.network) == 0 &&
      output.address_plan == {
        public = { ap-northeast-2a = "10.64.0.0/24", ap-northeast-2c = "10.64.1.0/24" }
        app    = { ap-northeast-2a = "10.64.4.0/24", ap-northeast-2c = "10.64.5.0/24" }
        db     = { ap-northeast-2a = "10.64.8.0/24", ap-northeast-2c = "10.64.9.0/24" }
      }
    )
    error_message = "AZ 입력 순서를 바꿔도 주소표는 같아야 합니다."
  }
}

run "r03_public" {
  variables { step = 3 }
  assert {
    condition     = length(output.network) == 1 && toset(keys(output.network.public.subnet_ids)) == toset(var.azs) && length(aws_route.internet) == 0
    error_message = "public 두 곳만 만들고 아직 인터넷 경로는 열지 않습니다."
  }
}

run "r04_app" {
  variables { step = 4 }
  assert {
    condition     = length(output.network) == 2 && toset(keys(output.network.app.subnet_ids)) == toset(var.azs) && output.network.public == run.r03_public.network.public
    error_message = "기존 public을 유지하면서 앱 서브넷을 추가해야 합니다."
  }
}

run "r05_db" {
  variables { step = 5 }
  assert {
    condition = (
      toset(keys(output.network.db.subnet_ids)) == toset(var.azs) &&
      length(distinct([for tier in output.network : tier.route_table_id])) == 3 &&
      length(aws_internet_gateway.this) == 0
    )
    error_message = "세 계층이 각각 전용 라우팅 테이블을 가져야 합니다."
  }
}

run "r06_internet" {
  variables { step = 6 }
  assert {
    condition = (
      length(aws_route.internet) == 1 &&
      aws_route.internet[0].destination_cidr_block == "0.0.0.0/0" &&
      aws_route.internet[0].gateway_id == aws_internet_gateway.this[0].id &&
      aws_route.internet[0].route_table_id == output.network.public.route_table_id &&
      length(output.security_group_ids) == 0
    )
    error_message = "기본 경로는 public 테이블에서 IGW로 향해야 합니다."
  }
}

run "r07_https" {
  variables { step = 7 }
  assert {
    condition = (
      length(output.security_group_ids) == 1 &&
      aws_vpc_security_group_ingress_rule.https[0].security_group_id == output.security_group_ids.alb &&
      aws_vpc_security_group_ingress_rule.https[0].cidr_ipv4 == var.client_cidr &&
      aws_vpc_security_group_ingress_rule.https[0].ip_protocol == "tcp" &&
      aws_vpc_security_group_ingress_rule.https[0].from_port == 443 &&
      aws_vpc_security_group_ingress_rule.https[0].to_port == 443
    )
    error_message = "테스트 PC에서 ALB로 향하는 TCP 443만 열어야 합니다."
  }
}

run "r08_app_access" {
  variables { step = 8 }
  assert {
    condition = length(output.security_group_ids) == 2 && module.alb_to_app[0].connection == {
      source_sg_id      = output.security_group_ids.alb
      destination_sg_id = output.security_group_ids.app
      port              = 8080
    }
    error_message = "앱의 8080 포트에는 ALB 보안 그룹만 연결합니다."
  }
}

run "r09_db_access" {
  variables { step = 9 }
  assert {
    condition = length(aws_db_subnet_group.this) == 0 && module.app_to_db[0].connection == {
      source_sg_id      = output.security_group_ids.app
      destination_sg_id = output.security_group_ids.db
      port              = 5432
    }
    error_message = "DB의 5432 포트에는 앱 보안 그룹만 연결합니다."
  }
}

run "r10_rds" {
  variables { step = 10 }
  assert {
    condition = (
      output.vpc_id == run.r01_vpc.vpc_id && output.network == run.r05_db.network &&
      output.db_subnet_group_name == "commerce-dev-db" &&
      toset(aws_db_subnet_group.this[0].subnet_ids) == toset(values(output.network.db.subnet_ids))
    )
    error_message = "기존 VPC와 서브넷을 유지하고 DB 서브넷만 RDS에 전달합니다."
  }
}

run "reject_duplicate_az" {
  command = plan
  variables {
    step = 2
    azs  = ["ap-northeast-2a", "ap-northeast-2a"]
  }
  expect_failures = [var.azs]
}

run "reject_unavailable_az" {
  command = plan
  variables {
    step = 2
    azs  = ["ap-northeast-2a", "ap-northeast-2b"]
  }
  expect_failures = [data.aws_availability_zones.available]
}

run "reject_open_ingress" {
  command = plan
  variables {
    step        = 7
    client_cidr = "0.0.0.0/0"
  }
  expect_failures = [var.client_cidr]
}

run "reject_invalid_step" {
  command = plan
  variables { step = 1.5 }
  expect_failures = [var.step]
}
