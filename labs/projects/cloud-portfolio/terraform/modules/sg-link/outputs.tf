output "connection" {
  description = "적용한 TCP 규칙의 출발지, 목적지와 서비스 포트"
  value = {
    source_sg_id      = aws_vpc_security_group_egress_rule.source.security_group_id
    destination_sg_id = aws_vpc_security_group_ingress_rule.destination.security_group_id
    port              = aws_vpc_security_group_ingress_rule.destination.from_port
  }
}
