variable "name" {
  type     = string
  nullable = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9_-]{1,76}$", var.name))
    error_message = "큐 이름은 영문, 숫자, 밑줄, 하이픈으로 1~76자를 입력하세요. 끝의 4자리는 -dlq에 사용합니다."
  }
}

variable "retention_days" {
  type = object({
    source = number
    dlq    = number
  })
  nullable = false

  validation {
    condition = try(
      var.retention_days.source >= 1 &&
      var.retention_days.source < var.retention_days.dlq &&
      var.retention_days.dlq <= 14 &&
      floor(var.retention_days.source) == var.retention_days.source &&
      floor(var.retention_days.dlq) == var.retention_days.dlq,
      false
    )
    error_message = "보관 기간은 1 ≤ 원본 < DLQ ≤ 14를 만족하는 정수 일수여야 합니다."
  }
}
