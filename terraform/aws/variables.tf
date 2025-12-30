variable "project_name" {
  type        = string
  description = "Prefix for AWS resources."
}

variable "aws_region" {
  type        = string
  description = "AWS region."
  default     = "us-east-1"
}

