variable "vpc_id" {
  description = "ID of the existing VPC managed outside this module."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^vpc-([a-f0-9]{8}|[a-f0-9]{17})$", var.vpc_id))
    error_message = "Expected an AWS VPC identifier."
  }
}

variable "region" {
  description = "Region of the supplied AWS provider in the commercial partition."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]+$", var.region))
    error_message = "Use a standard AWS region name."
  }
}

variable "subnets" {
  description = "Private IPv4 /24 networks from subnet-plan, by stable key."
  type = map(object({
    az         = string
    cidr_block = string
  }))
  nullable = false

  validation {
    condition = try(
      length(var.subnets) >= 2 &&
      length(distinct([for s in var.subnets : s.cidr_block])) == length(var.subnets) &&
      length(distinct([for s in var.subnets : s.az])) == length(var.subnets) &&
      alltrue([for k, s in var.subnets :
        can(regex("^[a-z][a-z0-9-]{0,30}$", k)) &&
        can(regex("^[a-z]{2}-[a-z]+-[0-9]+[a-z]$", s.az)) &&
        startswith(s.cidr_block, "10.") && s.cidr_block == "${cidrhost(s.cidr_block, 0)}/24"
      ]),
      false
    )
    error_message = "Provide two or more distinct AZs and canonical private /24 networks."
  }
}

variable "reader_role_arn" {
  description = "One IAM role allowed to read artifacts through this endpoint."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^arn:aws:iam::[0-9]{12}:role/[a-zA-Z0-9+=,.@_/-]+$", var.reader_role_arn))
    error_message = "An explicit IAM role ARN without wildcards is required."
  }
}

variable "artifact_bucket" {
  description = "Name of an existing same-region bucket. This exercise accepts a restricted naming subset."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", var.artifact_bucket))
    error_message = "Use a single bucket name with no path, dots, or wildcards."
  }
}
