variable "name" {
  description = "환경을 포함한 서비스 이름"
  type        = string
}

variable "frontend" {
  description = "기존 내부 ALB에 할당받은 HTTPS 라우팅 정보"
  type = object({
    vpc_id       = string
    listener_arn = string
    source_sg_id = string
    hostname     = string
    priority     = number
  })

  validation {
    condition = (
      can(regex("^[a-z0-9-]+(\\.[a-z0-9-]+)+$", var.frontend.hostname)) &&
      var.frontend.priority >= 1 && var.frontend.priority <= 50000 &&
      floor(var.frontend.priority) == var.frontend.priority
    )
    error_message = "와일드카드 없는 호스트 이름과 리스너 우선순위 1~50000을 지정하세요."
  }
}

variable "servers" {
  description = "이 서비스 전용 EC2와 기본 ENI. 키는 교체해도 유지할 논리 이름입니다."
  type = map(object({
    instance_id = string
    eni_id      = string
    az          = string
  }))
  nullable = false

  validation {
    condition     = length(distinct([for s in values(var.servers) : s.eni_id])) == length(var.servers)
    error_message = "서버마다 서로 다른 기본 ENI가 필요합니다."
  }
}

variable "maintenance_server" {
  description = "트래픽에서 뺄 서버 하나의 키. null이면 모두 등록합니다."
  type        = string
  default     = null
}
