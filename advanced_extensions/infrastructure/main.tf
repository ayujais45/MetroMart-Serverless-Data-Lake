
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "MetroMart project name"
  type        = string
  default     = "metromart-data-lake"
}

resource "aws_s3_bucket" "data_lake" {
  bucket = "${var.project_name}-storage"

  tags = {
    Project     = "MetroMart"
    Environment = "Development"
    ManagedBy   = "Terraform"
  }
}

resource "aws_glue_catalog_database" "data_catalog" {
  name = "metromart_catalog"
}

resource "aws_cloudwatch_log_group" "pipeline_logs" {
  name              = "/metromart/data-lake/pipeline"
  retention_in_days = 30
}
