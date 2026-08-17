# Deployment

## Local (supported today)

```bash
pip install -r requirements.txt
uvicorn src.main:app --reload
# API at http://localhost:8000, docs at http://localhost:8000/docs
```

## Docker (supported today)

```bash
docker compose up --build
```

## AWS (design only — not deployed, requires explicit approval before any `terraform apply`)

The target architecture (`docs/architecture.md`) has no Terraform in this repository yet —
this project's flagship priority is the working local prototype first. When the AWS design is
implemented as Terraform, the workflow will be:

```bash
cd infrastructure/terraform
terraform init
terraform plan   # always review the plan first
# terraform apply — never run without explicit sign-off; this provisions billed resources
```

Estimated cost range for the target design: `docs/cost-analysis.md`. No NAT Gateways, EKS
clusters, GPU instances, or cross-region resources would be provisioned without separate
approval, per this project's cost-safety rules.
