output "step" {
  description = "적용한 실습 단계"
  value       = var.step
}

output "vpc_id" {
  description = "개발 VPC ID"
  value       = aws_vpc.this.id
}

output "address_plan" {
  description = "2단계에서 검토할 계층별 AZ와 CIDR 배정표"
  value       = var.step >= 2 ? local.cidrs : null
}

output "network" {
  description = "현재 만든 계층별 서브넷 ID와 라우팅 테이블 ID"
  value       = module.subnet_tier
}

output "security_group_ids" {
  description = "ALB, 앱, DB에 연결할 보안 그룹 ID"
  value       = { for name, sg in aws_security_group.this : name => sg.id }
}

output "db_subnet_group_name" {
  description = "RDS 배포에 사용할 DB 서브넷 그룹 이름"
  value       = one(aws_db_subnet_group.this[*].name)
}
