mock_provider "aws" {
  mock_data "aws_lb" {
    defaults = {
      internal           = true
      load_balancer_type = "application"
      arn                = "arn:aws:elasticloadbalancing:ap-northeast-2:123456789012:loadbalancer/app/dev-internal/0123456789abcdef"
      security_groups    = ["sg-0123456789abcdef0"]
      vpc_id             = "vpc-0123456789abcdef0"
    }
  }
  mock_data "aws_lb_listener" {
    defaults = {
      protocol = "HTTPS"
      arn      = "arn:aws:elasticloadbalancing:ap-northeast-2:123456789012:listener/app/dev-internal/0123456789abcdef/0123456789abcdef"
    }
  }
}

variables {
  account_id = "123456789012"
  frontend = {
    alb_name     = "dev-internal"
    source_sg_id = "sg-0123456789abcdef0"
    hostname     = "api.dev.example.com"
    priority     = 120
  }
  server_ids = {
    api-a1 = "i-00000000000000001"
    api-a2 = "i-00000000000000002"
    api-c1 = "i-00000000000000003"
  }
  maintenance_server = null
}

override_data {
  target = data.aws_instance.server["api-a1"]
  values = {
    availability_zone    = "ap-northeast-2a"
    network_interface_id = "eni-00000000000000001"
    tags                 = { Service = "internal-api", Environment = "dev" }
  }
}

override_data {
  target = data.aws_instance.server["api-a2"]
  values = {
    availability_zone    = "ap-northeast-2a"
    network_interface_id = "eni-00000000000000002"
    tags                 = { Service = "internal-api", Environment = "dev" }
  }
}

override_data {
  target = data.aws_instance.server["api-c1"]
  values = {
    availability_zone    = "ap-northeast-2c"
    network_interface_id = "eni-00000000000000003"
    tags                 = { Service = "internal-api", Environment = "dev" }
  }
}

run "initial" {
  assert {
    condition     = length(output.interfaces) == 3 && tomap(output.members) == var.server_ids
    error_message = "SG 연결과 타깃 등록 대상은 각각 세 대여야 합니다."
  }
}

run "maintenance" {
  variables { maintenance_server = "api-a1" }
  assert {
    condition = (
      output.members == { api-a2 = var.server_ids["api-a2"], api-c1 = var.server_ids["api-c1"] } &&
      output.interfaces == run.initial.interfaces &&
      output.security_group_id == run.initial.security_group_id &&
      output.target_group_arn == run.initial.target_group_arn
    )
    error_message = "한 대의 등록만 해제하고 SG, ENI 연결, 타깃 그룹은 유지해야 합니다."
  }
}

run "restore" {
  assert {
    condition     = output.members == run.initial.members && output.interfaces == run.initial.interfaces
    error_message = "복귀 후 등록 상태와 보안 그룹 연결이 원래대로 유지되어야 합니다."
  }
}
