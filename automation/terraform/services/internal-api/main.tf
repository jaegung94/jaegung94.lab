locals {
  port = 8080
  # 점검 중인 서버에도 SG는 유지하고 트래픽만 제외합니다.
  interfaces = { for key, server in var.servers : key => server.eni_id }
}

module "selection" {
  source = "../../modules/target-selection"

  servers            = var.servers
  maintenance_server = var.maintenance_server
}

module "access" {
  source = "../../modules/server-access"

  name         = var.name
  vpc_id       = var.frontend.vpc_id
  source_sg_id = var.frontend.source_sg_id
  port         = local.port
  interfaces   = local.interfaces
}

module "targets" {
  source = "../../modules/http-targets"

  name        = var.name
  vpc_id      = var.frontend.vpc_id
  port        = local.port
  health_path = "/ready"
  targets     = module.selection.targets

  depends_on = [module.access]
}

resource "aws_lb_listener_rule" "api" {
  listener_arn = var.frontend.listener_arn
  priority     = var.frontend.priority

  action {
    type             = "forward"
    target_group_arn = module.targets.arn
  }

  condition {
    host_header {
      values = [var.frontend.hostname]
    }
  }
}
