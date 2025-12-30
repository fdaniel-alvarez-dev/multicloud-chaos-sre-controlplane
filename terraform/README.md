# Terraform (optional AWS mode)

This repo is mock-first locally. AWS is optional and designed to be deployed when credentials are present.

## Scope
- EKS cluster (minimal)
- CloudWatch logs/metrics (baseline)
- Placeholders for Managed Prometheus/Grafana integration

## Usage
```bash
cd terraform/aws
terraform init
terraform plan
```

You must configure AWS creds (env vars or profile) and a unique `project_name`.

