# Security

## What's implemented today

- **Input validation:** every uploaded file is opened and decoded via Pillow before use; a
  non-image file returns `400`, not a crash (`tests/integration/test_api.py::test_search_rejects_invalid_image`).
- **No secrets in the repo:** no API keys, credentials, or account IDs anywhere in this
  codebase. `.env.example` documents configuration shape without real values.
- **No PII:** the catalog is fully synthetic; there is no user data collected or stored by
  this prototype.
- **Dependency scanning:** `.github/workflows/ci.yml` runs `pip-audit` against
  `requirements.txt` on every push (informational — see note below).

## What's a documented target, not implemented

These apply to the AWS production design in `docs/architecture.md`, which is not deployed:

- Uploaded images would be scanned (e.g. size/type limits already enforced at the API
  Gateway/CloudFront layer) before ever reaching the embedding service.
- IAM least-privilege: the embedding service's execution role would only have read access to
  the S3 image bucket and write access to the vector store — no broad account permissions.
- Encryption at rest (S3 SSE, RDS encryption) and in transit (TLS via CloudFront/API Gateway)
  for all managed services.
- Rate limiting at the API Gateway layer to prevent embedding-service cost/DoS abuse.

## Known gap

`pip-audit` currently runs with `|| true` in CI, so a discovered vulnerability does not fail
the build — it's informational only, not a gate. That's a deliberate short-term trade-off
(a transitive dependency CVE with no available fix shouldn't block all development), tracked
as a limitation, not hidden. See `docs/limitations.md`.
