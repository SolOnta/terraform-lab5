resource "aws_iam_role" "scheduler_role" {
  name = "fedoryshyn-mykola-20-scheduler-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "scheduler.amazonaws.com"
      }
    }]
  })
}

resource "aws_iam_role_policy" "invoke_lambda" {
  name = "invoke-digest"
  role = aws_iam_role.scheduler_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "lambda:InvokeFunction"
      Effect = "Allow"
      Resource = var.lambda_arn
    }]
  })
}

resource "aws_scheduler_schedule" "hourly" {
  name = "fedoryshyn-mykola-20-hourly"

  schedule_expression = "rate(1 hour)"

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = var.lambda_arn
    role_arn = aws_iam_role.scheduler_role.arn
  }
}