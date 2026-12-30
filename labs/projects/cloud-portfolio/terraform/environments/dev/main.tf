# 01. 개발 환경의 주소 경계
locals {
  name = "commerce-dev"
}

resource "aws_vpc" "this" {
  cidr_block           = "10.64.0.0/20"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = { Name = local.name }
}

# 새 VPC의 기본 보안 그룹을 사용해도 통신이 열리지 않게 합니다.
resource "aws_default_security_group" "this" {
  vpc_id = aws_vpc.this.id

  tags = { Name = "${local.name}-default" }
}

resource "aws_flow_log" "this" {
  vpc_id               = aws_vpc.this.id
  traffic_type         = "ALL"
  log_destination_type = "s3"
  log_destination      = var.flow_log_destination_arn

  tags = { Name = local.name }
}

# 02. 계정에서 사용 가능한 표준 AZ인지 확인
data "aws_availability_zones" "available" {
  count = var.step >= 2 ? 1 : 0
  state = "available"

  filter {
    name   = "zone-type"
    values = ["availability-zone"]
  }

  lifecycle {
    postcondition {
      condition     = alltrue([for az in var.azs : contains(self.names, az)])
      error_message = "선택한 AZ를 이 계정에서 사용할 수 없습니다. azs 값을 확인하세요."
    }
  }
}
