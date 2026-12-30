variable "name" {
  description = "계층 이름을 포함한 리소스 이름 접두사"
  type        = string
  nullable    = false
}

variable "vpc_id" {
  description = "서브넷과 라우팅 테이블이 속할 VPC ID"
  type        = string
  nullable    = false
}

variable "cidrs" {
  description = "가용 영역 이름을 키로 쓰는 IPv4 서브넷 대역"
  type        = map(string)
  nullable    = false

  validation {
    condition     = length(var.cidrs) >= 2 && length(distinct(values(var.cidrs))) == length(var.cidrs)
    error_message = "최소 두 AZ에 서로 다른 CIDR을 지정하세요."
  }
}
