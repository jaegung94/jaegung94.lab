variable "name" {
  type        = string
  description = "보안 그룹의 이름 접두사"
}

variable "vpc_id" {
  type        = string
  description = "대상 서버의 VPC"
}

variable "source_sg_id" {
  type        = string
  description = "연결을 시작할 보안 그룹 ID"
}

variable "port" {
  type        = number
  description = "허용할 TCP 포트 한 개"
  validation {
    condition     = var.port >= 1 && var.port <= 65535 && floor(var.port) == var.port
    error_message = "TCP 포트는 1~65535 범위의 정수여야 합니다."
  }
}

variable "interfaces" {
  type        = map(string)
  description = "서버 논리 이름별 기본 네트워크 인터페이스 ID"
  nullable    = false
}
