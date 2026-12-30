# 07–09. 각 단계에서 새로 필요한 보안 그룹만 추가합니다.
resource "aws_security_group" "this" {
  for_each = { for tier, step in { alb = 7, app = 8, db = 9 } : tier => step if var.step >= step }

  name        = "${local.name}-${each.key}"
  description = "Commerce dev ${each.key}"
  vpc_id      = aws_vpc.this.id

  tags = { Name = "${local.name}-${each.key}" }
}

# 07. 테스트 PC → ALB
resource "aws_vpc_security_group_ingress_rule" "https" {
  count             = var.step >= 7 ? 1 : 0
  security_group_id = aws_security_group.this["alb"].id
  cidr_ipv4         = var.client_cidr
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
}

# 08. ALB → 앱
module "alb_to_app" {
  source = "../../modules/sg-link"
  count  = var.step >= 8 ? 1 : 0

  source_sg_id      = aws_security_group.this["alb"].id
  destination_sg_id = aws_security_group.this["app"].id
  port              = 8080
}

# 09. 앱 → PostgreSQL
module "app_to_db" {
  source = "../../modules/sg-link"
  count  = var.step >= 9 ? 1 : 0

  source_sg_id      = aws_security_group.this["app"].id
  destination_sg_id = aws_security_group.this["db"].id
  port              = 5432
}
