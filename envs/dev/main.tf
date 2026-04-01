resource "aws_s3_bucket" "digest_bucket" {
  bucket = "fedoryshyn-mykola-20-digest"

  tags = {
    Name = "Digest Bucket"
    Lab  = "lab4"
  }
}

resource "aws_s3_bucket_versioning" "digest_versioning" {
  bucket = aws_s3_bucket.digest_bucket.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "digest_block" {
  bucket = aws_s3_bucket.digest_bucket.id

  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}
module "lambda" {
  source = "../../modules/lambda"
}
module "scheduler" {
  source = "../../modules/scheduler"

  lambda_arn = module.lambda.lambda_arn
}

module "api_gateway" {
  source = "../../modules/api_gateway"

  lambda_invoke_arn = module.lambda.api_lambda_invoke_arn
  lambda_name       = module.lambda.api_lambda_name
}