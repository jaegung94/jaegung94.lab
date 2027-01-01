output "subnets" {
  description = "Address plan, including each subnet's AZ."
  value       = module.plan.subnets
}

output "spare_ips" {
  description = "Budget left per subnet after surge and reserve."
  value       = module.plan.headroom
}

output "paths" {
  description = "Subnet and route table IDs for downstream wiring."
  value       = module.paths.paths
}
