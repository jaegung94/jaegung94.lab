output "subnet_ids" {
  description = "가용 영역별 서브넷 ID"
  value       = { for az, subnet in aws_subnet.this : az => subnet.id }
}

output "route_table_id" {
  description = "계층 전용 라우팅 테이블 ID"
  value       = aws_route_table.this.id
}
