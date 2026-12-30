variable "account_id" {
  description = "실습을 허용할 AWS 계정 ID"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id))
    error_message = "실습 계정 ID 12자리를 지정하세요."
  }
}

variable "step" {
  description = "이번에 완성할 단계. 값을 낮추면 이후 단계의 리소스가 삭제됩니다."
  type        = number
  nullable    = false

  validation {
    condition     = contains(range(1, 11), var.step)
    error_message = "step은 1부터 10까지의 정수입니다."
  }
}

variable "azs" {
  description = "서울 리전의 가용 영역 두 곳. 이름순으로 서브넷 번호를 할당합니다."
  type        = list(string)
  default     = ["ap-northeast-2a", "ap-northeast-2c"]
  nullable    = false

  validation {
    condition     = length(var.azs) == 2 && length(distinct(var.azs)) == 2 && alltrue([for az in var.azs : can(regex("^ap-northeast-2[a-z]$", az))])
    error_message = "서울 리전의 서로 다른 가용 영역 두 곳을 지정하세요."
  }
}

variable "client_cidr" {
  description = "HTTPS 접속을 허용할 테스트 PC의 공인 IPv4 주소 한 개. 기본값은 문서용 주소입니다."
  type        = string
  default     = "203.0.113.10/32"
  nullable    = false

  validation {
    condition     = can(cidrnetmask(var.client_cidr)) && endswith(var.client_cidr, "/32")
    error_message = "client_cidr에는 단일 IPv4 /32만 허용합니다."
  }
}

variable "flow_log_destination_arn" {
  description = "로그 수신 정책이 준비된 전용 S3 버킷 ARN"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^arn:aws:s3:::[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$", var.flow_log_destination_arn))
    error_message = "전용 S3 로그 버킷의 ARN을 접두 경로 없이 입력하세요."
  }
}
