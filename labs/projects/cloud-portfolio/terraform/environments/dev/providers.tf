provider "aws" {
  region              = "ap-northeast-2"
  allowed_account_ids = [var.account_id]

  default_tags {
    tags = {
      Service     = "commerce"
      Environment = "dev"
      ManagedBy   = "Terraform"
    }
  }
}
