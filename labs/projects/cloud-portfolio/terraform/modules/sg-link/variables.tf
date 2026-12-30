variable "source_sg_id" {
  description = "TCP 연결을 시작하는 보안 그룹 ID"
  type        = string
  nullable    = false
}

variable "destination_sg_id" {
  description = "TCP 연결을 받는 보안 그룹 ID"
  type        = string
  nullable    = false
}

variable "port" {
  description = "대상 서비스의 TCP 포트"
  type        = number
  nullable    = false

  validation {
    condition     = var.port >= 1 && var.port <= 65535 && floor(var.port) == var.port
    error_message = "1~65535 사이의 정수 포트를 지정하세요."
  }
}
