variable "servers" {
  description = "서버별 인스턴스 ID와 실제 가용 영역"
  type = map(object({
    instance_id = string
    az          = string
  }))
  nullable = false

  validation {
    condition = (
      length(distinct([for server in var.servers : server.instance_id])) == length(var.servers) &&
      alltrue([for name, server in var.servers : try(trimspace(name) != "" && trimspace(server.az) != "" && trimspace(server.instance_id) != "", false)])
    )
    error_message = "이름, ID, AZ를 모두 입력하고 중복된 인스턴스 ID를 제거하세요."
  }
}

variable "maintenance_server" {
  description = "일시적으로 제외할 서버 키 하나. null이면 전체 등록"
  type        = string
  default     = null
  validation {
    condition     = var.maintenance_server == null ? true : contains(keys(var.servers), var.maintenance_server)
    error_message = "점검 대상은 servers에 정의한 이름 중 하나여야 합니다."
  }
}
