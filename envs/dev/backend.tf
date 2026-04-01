terraform {
  backend "s3" {
    bucket       = "tf-state-lab4-fedoryshyn-mykola-20"
    key          = "dev/terraform.tfstate"
    region       = "eu-central-1"
    use_lockfile = true
  }
}

