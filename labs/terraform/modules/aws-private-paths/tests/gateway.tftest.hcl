mock_provider "aws" {}

variables {
  region          = "ap-northeast-2"
  vpc_id          = "vpc-00000000000000000"
  reader_role_arn = "arn:aws:iam::000000000000:role/example-reader"
  artifact_bucket = "example-lab-artifacts"
  subnets = {
    blue  = { az = "ap-northeast-2a", cidr_block = "10.42.10.0/24" }
    green = { az = "ap-northeast-2c", cidr_block = "10.42.20.0/24" }
  }
}

run "private_routes" {
  command = plan

  assert {
    condition = (
      toset(keys(aws_subnet.private)) == toset(keys(var.subnets)) &&
      toset(keys(aws_route_table_association.private)) == toset(keys(var.subnets)) &&
      toset(keys(aws_route_table.private)) == toset(keys(var.subnets)) &&
      alltrue([for s in aws_subnet.private : !s.map_public_ip_on_launch])
    )
    error_message = "Provide a dedicated route table association for every private subnet."
  }
  assert {
    condition = (
      aws_vpc_endpoint.artifacts.service_name == "com.amazonaws.ap-northeast-2.s3" &&
      aws_vpc_endpoint.artifacts.vpc_endpoint_type == "Gateway"
    )
    error_message = "Expect the regional S3 gateway endpoint."
  }
  assert {
    condition = (
      length(jsondecode(aws_vpc_endpoint.artifacts.policy).Statement) == 1 &&
      jsondecode(aws_vpc_endpoint.artifacts.policy).Statement[0].Effect == "Allow" &&
      jsondecode(aws_vpc_endpoint.artifacts.policy).Statement[0].Principal == "*" &&
      jsondecode(aws_vpc_endpoint.artifacts.policy).Statement[0].Action == "s3:GetObject" &&
      jsondecode(aws_vpc_endpoint.artifacts.policy).Statement[0].Resource == "arn:aws:s3:::example-lab-artifacts/releases/*" &&
      jsondecode(aws_vpc_endpoint.artifacts.policy).Statement[0].Condition.ArnEquals["aws:PrincipalArn"] == var.reader_role_arn
    )
    error_message = "Do not broaden the action, artifact prefix or reader role."
  }
}

run "reject_wildcard_role" {
  command = plan
  variables {
    reader_role_arn = "arn:aws:iam::000000000000:role/*"
  }
  expect_failures = [var.reader_role_arn]
}

run "reject_bucket_path" {
  command = plan
  variables {
    artifact_bucket = "example-lab-artifacts/*"
  }
  expect_failures = [var.artifact_bucket]
}

run "reject_cross_region" {
  command = plan
  variables {
    subnets = {
      blue  = { az = "ap-northeast-2a", cidr_block = "10.42.10.0/24" }
      green = { az = "us-east-1a", cidr_block = "10.42.20.0/24" }
    }
  }
  expect_failures = [aws_subnet.private["green"]]
}
