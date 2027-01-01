output "subnets" {
  description = "AZ and IPv4 CIDR by stable workload key."
  value       = local.subnets
}

output "headroom" {
  description = "Uncommitted IPv4 addresses after planned surge and reserve, per subnet."
  value       = local.headroom
}
