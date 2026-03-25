provider "aws" { region = "eu-central-1" }

locals {
  prefix = "zherebetskyi-myron-06"
}

module "backend" {
  source        = "../../modules/lambda"
  function_name = "${local.prefix}-analytics"
  source_file   = "../../src/app.py"
}

module "api" {
  source               = "../../modules/api_gateway"
  api_name             = "${local.prefix}-http-api"
  lambda_invoke_arn    = module.backend.invoke_arn
  lambda_function_name = module.backend.function_name
}

output "api_url" { value = module.api.api_endpoint }