output "security_group_id" {
  description = "내부 API 전용 SG"
  value       = module.api.security_group_id
}

output "interfaces" {
  description = "SG가 적용된 서버별 ENI"
  value       = module.api.interfaces
}

output "target_group_arn" {
  description = "상태 확인용 타깃 그룹 ARN"
  value       = module.api.target_group_arn
}

output "members" {
  description = "등록 대상으로 선언한 서버"
  value       = module.api.members
}
