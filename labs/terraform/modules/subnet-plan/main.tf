locals {
  # A new map key must not change another subnet's address.
  subnets = {
    for key, zone in var.zones : key => {
      az         = zone.az
      cidr_block = cidrsubnet(var.vpc_cidr, 8, zone.slot)
    }
  }

  # This is a design budget, not observed free IP capacity.
  headroom = {
    for key, zone in var.zones :
    key => 251 - zone.steady_ips - zone.surge_ips - zone.reserve_ips
  }
}
