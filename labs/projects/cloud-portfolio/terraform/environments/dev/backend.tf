terraform {
  backend "s3" {
    key          = "commerce/dev/network/terraform.tfstate"
    region       = "ap-northeast-2"
    encrypt      = true
    use_lockfile = true
  }
}
