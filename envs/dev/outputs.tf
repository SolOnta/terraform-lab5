output "api_invoke_url" {
  value = module.api_gateway.invoke_url
}

output "digest_bucket_name" {
  value = aws_s3_bucket.digest_bucket.bucket
}