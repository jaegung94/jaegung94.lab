mock_provider "aws" {}

variables {
  network = {
    id              = "vpc-00000000000000000"
    cidr            = "10.42.0.0/16"
    bucket          = "example-lab-artifacts"
    reader_role_arn = "arn:aws:iam::000000000000:role/example-reader"
  }
  zones = {
    blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 180, surge_ips = 40, reserve_ips = 20 }
    green = { az = "ap-northeast-2c", slot = 20, steady_ips = 200, surge_ips = 31, reserve_ips = 20 }
  }
}

run "two_paths" {
  command = plan
  assert {
    condition = (
      toset(keys(output.paths)) == toset(keys(var.zones)) &&
      output.subnets["green"].cidr_block == "10.42.20.0/24" &&
      output.spare_ips["green"] == 0 && output.spare_ips["blue"] == 11
    )
    error_message = "Every planned key must have a path and the original address budget."
  }
}

run "three_paths" {
  command = plan
  variables {
    zones = {
      amber = { az = "ap-northeast-2b", slot = 30, steady_ips = 70, surge_ips = 20, reserve_ips = 10 }
      blue  = { az = "ap-northeast-2a", slot = 10, steady_ips = 180, surge_ips = 40, reserve_ips = 20 }
      green = { az = "ap-northeast-2c", slot = 20, steady_ips = 200, surge_ips = 31, reserve_ips = 20 }
    }
  }
  assert {
    condition = (
      toset(keys(output.paths)) == toset(keys(var.zones)) &&
      alltrue([
        for key, previous in run.two_paths.subnets :
        try(output.subnets[key] == previous, false)
      ]) &&
      output.spare_ips["amber"] == 151
    )
    error_message = "Adding amber must preserve the AZ and CIDR of every existing subnet."
  }
}
