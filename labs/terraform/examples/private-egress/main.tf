locals {
  region = "ap-northeast-2"
}

provider "aws" {
  region = local.region
}

module "plan" {
  source = "../../modules/subnet-plan"

  vpc_cidr = var.network.cidr
  zones    = var.zones
}

module "paths" {
  source = "../../modules/aws-private-paths"

  region          = local.region
  vpc_id          = var.network.id
  subnets         = module.plan.subnets
  artifact_bucket = var.network.bucket
  reader_role_arn = var.network.reader_role_arn
}
