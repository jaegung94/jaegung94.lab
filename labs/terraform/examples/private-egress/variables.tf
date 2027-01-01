variable "network" {
  description = "External dependencies supplied together by the test fixture."
  type = object({
    id              = string
    cidr            = string
    bucket          = string
    reader_role_arn = string
  })
  nullable = false
}

variable "zones" {
  description = "Address budgets per stable key, validated by the planning module."
  type = map(object({
    az          = string
    slot        = number
    steady_ips  = number
    surge_ips   = number
    reserve_ips = number
  }))
  nullable = false
}
