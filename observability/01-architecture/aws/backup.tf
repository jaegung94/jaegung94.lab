resource "aws_backup_vault" "store" {
  name = "${local.region_name}-stores"
}

resource "aws_iam_role" "backup" {
  for_each = toset(["Backup", "Restore"])
  name     = "${local.region_name}-s3-${lower(each.key)}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = local.service_principals.backup }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEqualsIfExists = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
      }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "backup" {
  for_each   = aws_iam_role.backup
  role       = each.value.name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/AWSBackupServiceRolePolicyForS3${each.key}"
}

resource "aws_backup_plan" "daily" {
  name = "${local.region_name}-daily"
  rule {
    rule_name         = "daily-s3-snapshot"
    target_vault_name = aws_backup_vault.store.name
    schedule          = "cron(0 16 * * ? *)"
    start_window      = 120
    completion_window = 10080
    lifecycle {
      delete_after = 35
    }
  }
}

resource "aws_backup_selection" "stores" {
  name         = "loki-tempo-buckets"
  plan_id      = aws_backup_plan.daily.id
  iam_role_arn = aws_iam_role.backup["Backup"].arn
  resources    = [for b in aws_s3_bucket.store : b.arn]
  depends_on   = [aws_s3_bucket_versioning.store, aws_iam_role_policy_attachment.backup]
}
