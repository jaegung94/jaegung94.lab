output "security_group_id" {
  description = "서버에 연결한 보안 그룹 ID"
  value       = aws_security_group.this.id
}

output "interfaces" {
  description = "이 모듈이 보안 그룹을 연결한 서버별 ENI"
  value       = { for key, item in aws_network_interface_sg_attachment.server : key => item.network_interface_id }
}
