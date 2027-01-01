variable "vpc_cidr" {
  description = "IPv4 parent network. This exercise uses a canonical /16 under 10.0.0.0/8."
  type        = string
  nullable    = false

  validation {
    condition = try(
      startswith(var.vpc_cidr, "10.") &&
      endswith(var.vpc_cidr, "/16") &&
      var.vpc_cidr == "${cidrhost(var.vpc_cidr, 0)}/16",
      false
    )
    error_message = "Use a canonical private IPv4 network such as 10.42.0.0/16."
  }
}

variable "zones" {
  description = "Stable logical keys. Each entry owns a /24 slot and a budget in IPv4 addresses."
  type = map(object({
    az          = string
    slot        = number
    steady_ips  = number
    surge_ips   = number
    reserve_ips = number
  }))
  nullable = false

  validation {
    condition = try(
      length(var.zones) >= 2 &&
      length(distinct([for z in var.zones : z.az])) == length(var.zones) &&
      length(distinct([for z in var.zones : z.slot])) == length(var.zones) &&
      alltrue([for k, z in var.zones :
        can(regex("^[a-z][a-z0-9-]{0,30}$", k)) &&
        can(regex("^[a-z]{2}-[a-z]+-[0-9]+[a-z]$", z.az)) &&
        z.slot >= 0 && z.slot <= 255 && floor(z.slot) == z.slot
      ]),
      false
    )
    error_message = "Use at least two unique standard AZ names, distinct integer slots 0..255 and stable lowercase keys."
  }

  validation {
    condition = try(alltrue([
      for z in var.zones :
      alltrue([for n in [z.steady_ips, z.surge_ips, z.reserve_ips] : n >= 0 && floor(n) == n]) &&
      z.steady_ips + z.surge_ips + z.reserve_ips <= 251
    ]), false)
    error_message = "Each /24 has 251 usable addresses. Steady, surge and reserve must be nonnegative integers within that total."
  }
}
