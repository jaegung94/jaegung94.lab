variable "account_id" {
  type        = string
  description = "허용된 개발 계정 ID"
  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id))
    error_message = "12자리 계정 ID를 입력하세요."
  }
}

variable "frontend" {
  description = "기존 ALB 이름과 전용 SG, 승인된 가상 호스트와 우선순위"
  type = object({
    alb_name     = string
    source_sg_id = string
    hostname     = string
    priority     = number
  })
}

variable "server_ids" {
  type        = map(string)
  description = "서비스 전용 EC2 인스턴스의 논리 이름과 ID"
  nullable    = false
  validation {
    condition = (
      length(var.server_ids) >= 2 &&
      length(distinct(values(var.server_ids))) == length(var.server_ids) &&
      alltrue([for id in values(var.server_ids) : can(regex("^i-[0-9a-f]{17}$", id))])
    )
    error_message = "중복 없는 EC2 ID를 두 개 이상 입력하세요."
  }
}

variable "maintenance_server" {
  type        = string
  description = "점검할 서버 키 하나 또는 null"
  default     = null
}
