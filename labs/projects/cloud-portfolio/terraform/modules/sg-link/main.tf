resource "aws_vpc_security_group_egress_rule" "source" {
  security_group_id            = var.source_sg_id
  referenced_security_group_id = var.destination_sg_id
  ip_protocol                  = "tcp"
  from_port                    = var.port
  to_port                      = var.port
}

resource "aws_vpc_security_group_ingress_rule" "destination" {
  security_group_id            = var.destination_sg_id
  referenced_security_group_id = var.source_sg_id
  ip_protocol                  = "tcp"
  from_port                    = var.port
  to_port                      = var.port
}
