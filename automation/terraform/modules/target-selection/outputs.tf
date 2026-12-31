output "targets" {
  description = "트래픽을 받을 서버만 남긴 이름과 인스턴스 ID"
  value       = { for name, server in local.active : name => server.instance_id }

  precondition {
    condition     = length(distinct([for server in values(local.active) : server.az])) >= 2
    error_message = "점검 대상을 제외한 뒤에도 최소 두 AZ에 서버가 남아야 합니다."
  }
}
