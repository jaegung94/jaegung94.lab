locals {
  active = { for name, server in var.servers : name => server if name != var.maintenance_server }
}
