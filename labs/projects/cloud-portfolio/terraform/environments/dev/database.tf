# 10. RDS가 사용할 수 있는 서브넷을 DB 전용 두 곳으로 제한합니다.
resource "aws_db_subnet_group" "this" {
  count      = var.step >= 10 ? 1 : 0
  name       = "${local.name}-db"
  subnet_ids = values(module.subnet_tier["db"].subnet_ids)

  tags = { Name = "${local.name}-db" }
}
