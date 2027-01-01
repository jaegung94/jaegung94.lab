variables {
  vpc_cidr = "10.42.0.0/16"
  zones = {
    blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 180, surge_ips = 40, reserve_ips = 20 }
    green = { az = "ap-northeast-2c", slot = 20, steady_ips = 200, surge_ips = 31, reserve_ips = 20 }
  }
}

run "baseline" {
  command = plan
  assert {
    condition     = output.subnets["blue"].cidr_block == "10.42.10.0/24" && output.headroom["blue"] == 11
    error_message = "Blue should have 11 uncommitted addresses."
  }
  assert {
    condition     = output.headroom["green"] == 0
    error_message = "An exact fit is valid, but has no margin beyond the reserve."
  }
}

run "insert_earlier_key" {
  command = plan
  variables {
    zones = {
      amber = { az = "ap-northeast-2b", slot = 0, steady_ips = 1, surge_ips = 0, reserve_ips = 0 }
      blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 180, surge_ips = 40, reserve_ips = 20 }
      green = { az = "ap-northeast-2c", slot = 20, steady_ips = 200, surge_ips = 31, reserve_ips = 20 }
    }
  }
  assert {
    condition = (
      output.subnets["blue"] == run.baseline.subnets["blue"] &&
      output.subnets["green"] == run.baseline.subnets["green"] &&
      output.subnets["amber"].cidr_block == "10.42.0.0/24"
    )
    error_message = "Adding a key before blue must not renumber existing networks."
  }
}

run "duplicate_slot" {
  command = plan
  variables {
    zones = {
      blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 30, surge_ips = 5, reserve_ips = 1 }
      green = { az = "ap-northeast-2c", slot = 10, steady_ips = 30, surge_ips = 5, reserve_ips = 1 }
    }
  }
  expect_failures = [var.zones]
}

run "duplicate_zone" {
  command = plan
  variables {
    zones = {
      blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 30, surge_ips = 5, reserve_ips = 1 }
      green = { az = "ap-northeast-2a", slot = 20, steady_ips = 30, surge_ips = 5, reserve_ips = 1 }
    }
  }
  expect_failures = [var.zones]
}

run "one_over_budget" {
  command = plan
  variables {
    zones = {
      blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 180, surge_ips = 40, reserve_ips = 20 }
      green = { az = "ap-northeast-2c", slot = 20, steady_ips = 200, surge_ips = 32, reserve_ips = 20 }
    }
  }
  expect_failures = [var.zones]
}

run "reject_negative_surge" {
  command = plan
  variables {
    zones = {
      blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 200, surge_ips = -1, reserve_ips = 20 }
      green = { az = "ap-northeast-2c", slot = 20, steady_ips = 100, surge_ips = 31, reserve_ips = 20 }
    }
  }
  expect_failures = [var.zones]
}

run "reject_host_bits" {
  command = plan
  variables {
    vpc_cidr = "10.42.1.0/16"
  }
  expect_failures = [var.vpc_cidr]
}
