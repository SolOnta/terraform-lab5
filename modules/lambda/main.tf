resource "aws_iam_role" "lambda_role" {
  name = "fedoryshyn-mykola-20-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
}

# CloudWatch logs
resource "aws_iam_role_policy_attachment" "basic_logs" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# S3 
resource "aws_iam_role_policy" "s3_access" {
  name = "fedoryshyn-mykola-20-s3-access"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = [
          "s3:ListBucket"
        ]
        Effect = "Allow"
        Resource = "arn:aws:s3:::fedoryshyn-mykola-20-digest"
      },
      {
        Action = [
          "s3:GetObject",
          "s3:PutObject"
        ]
        Effect = "Allow"
        Resource = "arn:aws:s3:::fedoryshyn-mykola-20-digest/*"
      }
    ]
  })
}

# Translate доступ
resource "aws_iam_role_policy" "translate_access" {
  name = "fedoryshyn-mykola-20-translate"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = [
          "translate:TranslateText"
        ]
        Effect   = "Allow"
        Resource = "*"
      }
    ]
  })
}

# Lambda 
resource "aws_lambda_function" "digest_lambda" {
  function_name = "fedoryshyn-mykola-20-digest"

  runtime = "python3.12"
  handler = "digest_lambda.lambda_handler"

  filename         = "${path.module}/../../src/digest_lambda.zip"
  source_code_hash = filebase64sha256("${path.module}/../../src/digest_lambda.zip")

  role = aws_iam_role.lambda_role.arn

  timeout = 15
}

# Lambda (API)
resource "aws_lambda_function" "api_lambda" {
  function_name = "fedoryshyn-mykola-20-api"

  runtime = "python3.12"
  handler = "api_lambda.lambda_handler"

  filename         = "${path.module}/../../src/api_lambda.zip"
  source_code_hash = filebase64sha256("${path.module}/../../src/api_lambda.zip")

  role = aws_iam_role.lambda_role.arn

  timeout = 20
}