resource "aws_iam_policy" "backend" {
  for_each = aws_s3_bucket.store
  name     = "${local.region_name}-${each.key}-store"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ListStore"
        Effect   = "Allow"
        Action   = ["s3:ListBucket", "s3:GetBucketLocation"]
        Resource = each.value.arn
      },
      {
        Sid    = "ManageBackendObjects"
        Effect = "Allow"
        Action = concat(
          ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"],
          each.key == "tempo" ? ["s3:GetObjectTagging", "s3:PutObjectTagging"] : []
        )
        Resource = "${each.value.arn}/*"
      }
    ]
  })
}

resource "aws_iam_role" "backend" {
  for_each = local.backends
  name     = "${local.region_name}-${each.key}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = local.service_principals.ec2 }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "backend" {
  for_each   = aws_iam_policy.backend
  role       = aws_iam_role.backend[each.key].name
  policy_arn = each.value.arn
}

resource "aws_iam_instance_profile" "backend" {
  for_each = aws_iam_role.backend
  name     = each.value.name
  role     = each.value.name
}
