resource "aws_lb_target_group" "this" {
  name_prefix          = "http-"
  target_type          = "instance"
  vpc_id               = var.vpc_id
  protocol             = "HTTP"
  port                 = var.port
  deregistration_delay = 300
  tags                 = { Name = var.name }

  health_check {
    protocol = "HTTP"
    port     = "traffic-port"
    path     = var.health_path
    matcher  = "200"
  }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_lb_target_group_attachment" "server" {
  for_each = var.targets

  target_group_arn = aws_lb_target_group.this.arn
  target_id        = each.value
  port             = var.port
}
