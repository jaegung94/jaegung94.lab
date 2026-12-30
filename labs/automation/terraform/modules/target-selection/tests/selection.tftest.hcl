variables {
  servers = {
    api-a1 = { instance_id = "i-1", az = "ap-northeast-2a" }
    api-a2 = { instance_id = "i-2", az = "ap-northeast-2a" }
    api-c1 = { instance_id = "i-3", az = "ap-northeast-2c" }
  }
}

run "all_registered" {
  command = plan
  assert {
    condition     = length(output.targets) == 3
    error_message = "평소에는 서버 전체를 등록해야 합니다."
  }
}

run "one_removed" {
  command = plan
  variables { maintenance_server = "api-a1" }
  assert {
    condition     = output.targets == { api-a2 = "i-2", api-c1 = "i-3" }
    error_message = "지정한 서버만 제외해야 합니다."
  }
}

run "restore" {
  command = plan
  variables { maintenance_server = null }
  assert {
    condition     = output.targets == run.all_registered.targets
    error_message = "다시 등록할 때 원래 이름과 ID를 복원해야 합니다."
  }
}

run "reject_missing_key" {
  command = plan
  variables { maintenance_server = "api-z9" }
  expect_failures = [var.maintenance_server]
}

run "reject_loss_of_zone" {
  command = plan
  variables { maintenance_server = "api-c1" }
  expect_failures = [output.targets]
}

run "reject_duplicate_instance" {
  command = plan
  variables {
    servers = {
      api-a1 = { instance_id = "i-1", az = "ap-northeast-2a" }
      api-c1 = { instance_id = "i-1", az = "ap-northeast-2c" }
    }
  }
  expect_failures = [var.servers]
}
