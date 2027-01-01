output "paths" {
  description = "Per-key subnet and route table IDs, ready after associations and endpoint creation."
  value = {
    for key, subnet in aws_subnet.private : key => {
      subnet_id      = subnet.id
      route_table_id = aws_route_table.private[key].id
    }
  }
  depends_on = [aws_route_table_association.private, aws_vpc_endpoint.artifacts]
}

output "endpoint_id" {
  description = "S3 gateway endpoint ID. This alone does not prove object access."
  value       = aws_vpc_endpoint.artifacts.id
}
