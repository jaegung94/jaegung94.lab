resource "aws_security_group" "this" {
  name_prefix = "${var.name}-"
  description = "TCP access from a single trusted group"
  vpc_id      = var.vpc_id
  tags        = { Name = var.name }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_vpc_security_group_ingress_rule" "tcp" {
  security_group_id            = aws_security_group.this.id
  referenced_security_group_id = var.source_sg_id
  ip_protocol                  = "tcp"
  from_port                    = var.port
  to_port                      = var.port
}

# 다른 소유자가 ENI의 전체 SG 목록을 관리하는 경우 이 방식을 사용하지 않습니다.
resource "aws_network_interface_sg_attachment" "server" {
  for_each = var.interfaces

  network_interface_id = each.value
  security_group_id    = aws_security_group.this.id
}
