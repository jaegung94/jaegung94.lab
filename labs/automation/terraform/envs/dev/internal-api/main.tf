provider "aws" {
  region              = "ap-northeast-2"
  allowed_account_ids = [var.account_id]
  default_tags {
    tags = {
      Service     = "internal-api"
      Environment = "dev"
      Owner       = "api-team"
      ManagedBy   = "Terraform"
    }
  }
}

data "aws_lb" "internal" {
  name = var.frontend.alb_name
  lifecycle {
    postcondition {
      condition     = self.internal && self.load_balancer_type == "application" && contains(self.security_groups, var.frontend.source_sg_id)
      error_message = "지정한 보안 그룹이 연결된 내부 ALB를 선택하세요."
    }
  }
}

data "aws_lb_listener" "https" {
  load_balancer_arn = data.aws_lb.internal.arn
  port              = 443

  lifecycle {
    postcondition {
      condition     = self.protocol == "HTTPS"
      error_message = "HTTPS 리스너가 필요합니다."
    }
  }
}

data "aws_instance" "server" {
  for_each    = var.server_ids
  instance_id = each.value

  filter {
    name   = "vpc-id"
    values = [data.aws_lb.internal.vpc_id]
  }

  lifecycle {
    postcondition {
      condition = (
        lookup(self.tags, "Service", "") == "internal-api" &&
        lookup(self.tags, "Environment", "") == "dev" &&
        !contains(keys(self.tags), "aws:autoscaling:groupName")
      )
      error_message = "Service=internal-api, Environment=dev 태그가 있는 독립 EC2만 지정하세요."
    }
  }
}

module "api" {
  source = "../../../services/internal-api"
  name   = "internal-api-dev"

  frontend = {
    vpc_id       = data.aws_lb.internal.vpc_id
    listener_arn = data.aws_lb_listener.https.arn
    source_sg_id = var.frontend.source_sg_id
    hostname     = var.frontend.hostname
    priority     = var.frontend.priority
  }
  servers = {
    for key, server in data.aws_instance.server : key => {
      instance_id = var.server_ids[key]
      eni_id      = server.network_interface_id
      az          = server.availability_zone
    }
  }
  maintenance_server = var.maintenance_server
}
