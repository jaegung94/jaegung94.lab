resource "aws_subnet" "private" {
  for_each = var.subnets

  vpc_id                  = var.vpc_id
  availability_zone       = each.value.az
  cidr_block              = each.value.cidr_block
  map_public_ip_on_launch = false

  tags = { Name = "private-${each.key}" }

  lifecycle {
    precondition {
      condition     = substr(each.value.az, 0, length(each.value.az) - 1) == var.region
      error_message = "Each subnet AZ must belong to the selected region."
    }
  }
}

resource "aws_route_table" "private" {
  for_each = var.subnets

  vpc_id = var.vpc_id
  tags   = { Name = "private-${each.key}" }
}

resource "aws_route_table_association" "private" {
  for_each = var.subnets

  subnet_id      = aws_subnet.private[each.key].id
  route_table_id = aws_route_table.private[each.key].id
}

resource "aws_vpc_endpoint" "artifacts" {
  vpc_id            = var.vpc_id
  service_name      = "com.amazonaws.${var.region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [for table in aws_route_table.private : table.id]

  # This endpoint filters access. The role also needs authorization in IAM.
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = "*"
      Action    = "s3:GetObject"
      Resource  = "arn:aws:s3:::${var.artifact_bucket}/releases/*"
      Condition = {
        ArnEquals = { "aws:PrincipalArn" = var.reader_role_arn }
      }
    }]
  })
}
