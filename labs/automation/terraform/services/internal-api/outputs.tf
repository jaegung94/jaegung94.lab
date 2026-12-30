output "security_group_id" {
  description = "내부 API용 보안 그룹"
  value       = module.access.security_group_id
}

output "interfaces" {
  description = "보안 그룹을 적용한 서버와 ENI"
  value       = module.access.interfaces
}

output "target_group_arn" {
  description = "ALB 타깃 상태 조회에 사용할 ARN"
  value       = module.targets.arn
}

output "members" {
  description = "트래픽을 받도록 구성한 서버별 인스턴스 ID"
  value       = module.targets.members
}
