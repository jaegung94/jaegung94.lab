variable "name" {
  type        = string
  description = "타깃 그룹의 Name 태그"
}

variable "vpc_id" {
  type        = string
  description = "ALB와 대상 서버가 속한 VPC"
}

variable "port" {
  type        = number
  description = "HTTP 요청과 상태 검사를 받을 포트"
  validation {
    condition     = var.port >= 1 && var.port <= 65535 && floor(var.port) == var.port
    error_message = "HTTP 포트는 1~65535 범위의 정수여야 합니다."
  }
}

variable "health_path" {
  type        = string
  description = "HTTP 200을 반환하는 준비 상태 검사 경로"
  validation {
    condition     = startswith(var.health_path, "/")
    error_message = "상태 검사 경로는 /로 시작해야 합니다."
  }
}

variable "targets" {
  type        = map(string)
  description = "트래픽을 받을 서버의 논리 이름과 인스턴스 ID"
  nullable    = false
  validation {
    condition     = length(var.targets) > 0 && length(distinct(values(var.targets))) == length(var.targets)
    error_message = "서로 다른 인스턴스를 한 대 이상 지정하세요."
  }
}
