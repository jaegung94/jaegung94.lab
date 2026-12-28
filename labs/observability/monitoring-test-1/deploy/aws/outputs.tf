output "bucket_names" {
  value = { for k, b in aws_s3_bucket.store : k => b.id }
}

output "backend_policy_arns" {
  value = { for k, p in aws_iam_policy.backend : k => p.arn }
}

output "backend_role_arns" {
  value = { for k, r in aws_iam_role.backend : k => r.arn }
}

output "backend_instance_profiles" {
  value = { for k, p in aws_iam_instance_profile.backend : k => p.name }
}

output "backup_vault_name" {
  value = aws_backup_vault.store.name
}

output "backup_role_arn" {
  value = aws_iam_role.backup["Backup"].arn
}

output "restore_role_arn" {
  value = aws_iam_role.backup["Restore"].arn
}
