# 02. /20 안에서 /24를 두 개씩 배정하고, 계층 사이에 확장 공간을 둡니다.
locals {
  tiers = {
    public = { step = 3, first = 0 }
    app    = { step = 4, first = 4 }
    db     = { step = 5, first = 8 }
  }

  cidrs = {
    for tier, config in local.tiers : tier => {
      for index, az in sort(var.azs) : az => cidrsubnet(aws_vpc.this.cidr_block, 4, config.first + index)
    }
  }
}

# 03–05. 같은 모듈에 계층별 주소표를 전달합니다.
module "subnet_tier" {
  source   = "../../modules/subnet-tier"
  for_each = { for tier, config in local.tiers : tier => config if var.step >= config.step }

  name   = "${local.name}-${each.key}"
  vpc_id = aws_vpc.this.id
  cidrs  = local.cidrs[each.key]

  depends_on = [data.aws_availability_zones.available]
}

# 06. public 라우팅 테이블에만 인터넷 기본 경로를 추가합니다.
resource "aws_internet_gateway" "this" {
  count  = var.step >= 6 ? 1 : 0
  vpc_id = aws_vpc.this.id

  tags = { Name = local.name }
}

resource "aws_route" "internet" {
  count                  = var.step >= 6 ? 1 : 0
  route_table_id         = module.subnet_tier["public"].route_table_id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.this[0].id
}
