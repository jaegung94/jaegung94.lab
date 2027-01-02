variables {
  name = "orders-dev"
}

run "four_days" {
  command = plan
  variables {
    retention_days = { source = 4, dlq = 14 }
  }
}

run "one_day_is_valid" {
  command = plan
  variables {
    retention_days = { source = 1, dlq = 14 }
  }
}

run "reject_equal_periods" {
  command = plan
  variables {
    retention_days = { source = 4, dlq = 4 }
  }
  expect_failures = [var.retention_days]
}

run "reject_fractional_days" {
  command = plan
  variables {
    retention_days = { source = 1.5, dlq = 14 }
  }
  expect_failures = [var.retention_days]
}

run "reject_over_limit" {
  command = plan
  variables {
    retention_days = { source = 4, dlq = 15 }
  }
  expect_failures = [var.retention_days]
}
