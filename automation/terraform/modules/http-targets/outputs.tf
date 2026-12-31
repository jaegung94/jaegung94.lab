output "arn" {
  description = "리스너가 전달할 타깃 그룹 ARN"
  value       = aws_lb_target_group.this.arn
}

output "members" {
  description = "등록을 관리하는 서버별 ID. 런타임 건강 상태는 별도로 조회합니다."
  value       = { for key, item in aws_lb_target_group_attachment.server : key => item.target_id }
}
