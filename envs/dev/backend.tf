terraform {
  required_version = ">= 1.10.0"
  backend "s3" {
    bucket       = "tf-state-lab4-zherebetskyi-myron-06"
    key          = "envs/dev/terraform.tfstate"
    region       = "eu-central-1"
    use_lockfile = true # Нативне блокування замість DynamoDB
  }
}