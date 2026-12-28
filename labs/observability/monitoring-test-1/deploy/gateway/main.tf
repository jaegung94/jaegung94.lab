terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.100.0"
    }
  }
}

provider "aws" {
  region = var.region
}

variable "region" { type = string }
variable "vpc_id" { type = string }
variable "private_subnet_ids" {
  type = set(string)
  validation {
    condition     = length(var.private_subnet_ids) == 3
    error_message = "Supply one private subnet per AZ across three AZs."
  }
}
variable "collector_security_group_id" { type = string }
variable "gateway_security_group_id" { type = string }
variable "gateway_asg_name" { type = string }
variable "certificate_arn" { type = string }
variable "private_zone_id" { type = string }
variable "ingest_fqdn" { type = string }

resource "aws_security_group" "nlb" {
  name_prefix = "telemetry-ingest-"
  description = "Private telemetry ingestion from enrolled collectors"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "from_collectors" {
  security_group_id            = aws_security_group.nlb.id
  referenced_security_group_id = var.collector_security_group_id
  ip_protocol                  = "tcp"
  from_port                    = 443
  to_port                      = 443
}

resource "aws_vpc_security_group_egress_rule" "to_gateways" {
  security_group_id            = aws_security_group.nlb.id
  referenced_security_group_id = var.gateway_security_group_id
  ip_protocol                  = "tcp"
  from_port                    = 8080
  to_port                      = 8080
}

resource "aws_vpc_security_group_ingress_rule" "from_nlb" {
  security_group_id            = var.gateway_security_group_id
  referenced_security_group_id = aws_security_group.nlb.id
  ip_protocol                  = "tcp"
  from_port                    = 8080
  to_port                      = 8080
}

resource "aws_lb" "ingest" {
  name_prefix                      = "telem-"
  internal                         = true
  load_balancer_type               = "network"
  subnets                          = var.private_subnet_ids
  security_groups                  = [aws_security_group.nlb.id]
  enable_cross_zone_load_balancing = true
}

resource "aws_lb_target_group" "gateway" {
  name_prefix = "ingst-"
  port        = 8080
  protocol    = "TCP"
  vpc_id      = var.vpc_id
  target_type = "instance"
  health_check {
    protocol = "HTTP"
    path     = "/ready"
    matcher  = "200"
  }
}

resource "aws_lb_listener" "tls" {
  load_balancer_arn = aws_lb.ingest.arn
  port              = 443
  protocol          = "TLS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = var.certificate_arn
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.gateway.arn
  }
}

resource "aws_autoscaling_attachment" "gateways" {
  autoscaling_group_name = var.gateway_asg_name
  lb_target_group_arn    = aws_lb_target_group.gateway.arn
}

resource "aws_route53_record" "ingest" {
  zone_id = var.private_zone_id
  name    = var.ingest_fqdn
  type    = "A"
  alias {
    name                   = aws_lb.ingest.dns_name
    zone_id                = aws_lb.ingest.zone_id
    evaluate_target_health = true
  }
}

output "ingestion_endpoint" {
  value = "https://${aws_route53_record.ingest.fqdn}"
}

output "target_group_arn" {
  value = aws_lb_target_group.gateway.arn
}
