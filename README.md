# StyleFind Visual Search

Upload a product photo, get back the 10 most visually similar items in a catalog.

**Status: Locally Tested Prototype.** The API, embedding pipeline, vector search, filtering,
and reranking all run and are covered by 19 passing automated tests. The multi-region AWS
deployment described below is a **documented design, not a deployed system** — see
[`docs/architecture.md`](docs/architecture.md) and [`docs/limitations.md`](docs/limitations.md)
for exactly what that means.

[![CI](https://github.com/vanessa9373/stylefind-visual-search/actions/workflows/ci.yml/badge.svg)](https://github.com/vanessa9373/stylefind-visual-search/actions/workflows/ci.yml)

---

## Business problem

A shopper sees a product they like and wants visually similar items from a retailer's catalog
— without knowing its name, brand, or SKU. Text search can't help when the only thing the
shopper has is a picture. See [`docs/requirements.md`](docs/requirements.md) for the full
requirements breakdown.

## Intended users

End shoppers (search-by-image on a retail site) and merchandising teams (who need the index to
stay current without manual tagging).

## Business goals

- Return relevant results fast enough to feel instant.
- Let merchandising steer results (category, price) without retraining anything.
- Keep the index current as the catalog changes.

## Functional requirements

Image upload/validation → embedding → vector search → metadata filtering → reranking →
top-10 results → on-demand reindexing. Full list: [`docs/requirements.md`](docs/requirements.md).

## Nonfunctional requirements

- **Latency target: sub-350ms end-to-end in production.** This is a target for a deployment
  using a real embedding model — **not something this prototype has measured**. See
  "Measured performance" below for what has actually been measured, and
  [`docs/limitations.md`](docs/limitations.md) for why those aren't the same number.
- Deterministic, reproducible catalog and embeddings (seeded).
- Zero external dependencies to run the demo — no dataset downloads, no API keys, no GPU.

## Assumptions and constraints

No GPU, no paid model API, no cloud spend for this build. Catalog is 100% synthetic
(procedurally generated shapes, not real product photos). Full list:
[`docs/requirements.md`](docs/requirements.md).

## Architecture diagram

Rendered Mermaid diagrams (high-level target design, what's actually implemented, request
sequence, trust boundary): [`diagrams/architecture.md`](diagrams/architecture.md).

## End-to-end request / data flow

`POST /search` with an image → validate → embed (`ClassicalCVEmbedder`) → k-NN search over a
50-candidate pool (`VectorIndex`) → hard filter by category/price → weighted rerank → top-10
JSON response with per-item similarity and final score. Full detail:
[`docs/architecture.md`](docs/architecture.md).

## Technology choices

Python, FastAPI, Pillow, NumPy, scikit-learn (local implementation) · OpenCLIP, OpenSearch
k-NN, RDS PostgreSQL, S3, CloudFront, Fargate/Lambda (target AWS design, not deployed). Why
each one: [`docs/architecture.md`](docs/architecture.md#managed-vs-custom-components-target-aws-design).

## Major design decisions

Three ADRs, each with context/decision/alternatives/consequences:
- [ADR-001: Classical CV embedding for the demo, OpenCLIP for production](docs/decisions/001-classical-cv-embedding.md)
- [ADR-002: sklearn NearestNeighbors locally, FAISS/OpenSearch in production](docs/decisions/002-vector-index-backend.md)
- [ADR-003: Filter before rerank, not after](docs/decisions/003-filter-before-rerank.md)

## Alternatives considered

Covered per-decision inside each ADR above (a mock/random embedding, a tiny CNN via
torchvision, FAISS locally, pgvector, rerank-then-filter).

## Security controls

Input validation on every upload, no secrets in the repo, dependency scanning in CI. Target
design (IAM least-privilege, encryption at rest/in transit, rate limiting) not implemented.
Full breakdown: [`docs/security.md`](docs/security.md).

## Reliability and disaster-recovery strategy

Single-process, in-memory, no persistence today — documented as a demo-scope limitation, not
hidden. Target design: multi-AZ, multi-region async replication, dead-letter queue for failed
reindex items. Full detail: [`docs/reliability.md`](docs/reliability.md).

## Scalability strategy

Brute-force k-NN is exact and fast up to the tested sizes (see benchmarks below) but is O(n)
per query — ADR-002 documents the FAISS/OpenSearch swap needed past demo scale.

## Monitoring and observability

`/health` and per-request latency in every response today. CloudWatch metrics, alarms,
structured logs, and X-Ray tracing are target-design only. Full detail:
[`docs/observability.md`](docs/observability.md).

## Cost assumptions

$0 for the local demo. Target AWS design: **~$595–805/month** for 50k searches/month against
a 100k-item catalog (dated 2026-08-16, assumptions documented). Full breakdown:
[`docs/cost-analysis.md`](docs/cost-analysis.md).

## Repository structure

```
stylefind-visual-search/
├── src/                 # catalog, embeddings, index, rerank, schemas, FastAPI app
├── tests/unit/           # embedding, index, rerank unit tests
├── tests/integration/     # FastAPI TestClient tests
├── scripts/              # build_index.py, benchmark_latency.py
├── sample-data/           # small exported catalog sample (metadata only)
├── docs/                  # requirements, architecture, ADRs, security, reliability,
│                          # observability, cost-analysis, deployment, testing,
│                          # limitations, model-card, recruiter-guide, interview-questions
├── diagrams/              # Mermaid architecture/sequence/trust-boundary diagrams
└── .github/workflows/     # CI: lint + test + dependency scan
```

## Local setup

```bash
pip install -r requirements.txt
uvicorn src.main:app --reload
# http://localhost:8000/docs for interactive API docs
```

Or with Docker: `docker compose up --build`. Full instructions: [`docs/deployment.md`](docs/deployment.md).

## Cloud deployment instructions

Not applicable yet — no Terraform exists for the AWS design in this repository. See
[`docs/deployment.md`](docs/deployment.md) for what that will look like (plan-then-apply, never
automatic, cost-reviewed first) when it's built.

## Testing instructions

```bash
pytest tests/ -v
ruff check src tests scripts
```

**Actual recorded result (2026-08-16): `19 passed, 6 warnings in 1.33s`.** Full coverage
breakdown and the warning explanation: [`docs/testing.md`](docs/testing.md).

## Demonstration steps

```bash
uvicorn src.main:app --reload &
curl -F "file=@sample-data/example.png" "http://localhost:8000/search?top_k=5"
curl http://localhost:8000/health
```

(No `sample-data/example.png` is committed — generate one with
`python -c "from src.catalog import generate_catalog; generate_catalog(1)[0].image.save('sample-data/example.png')"`,
or use the interactive docs at `/docs` to upload any image file directly.)

## Screenshots or verified output

Real, reproducible measured output (`docs/testing.md`, `docs/cost-analysis.md`):

```
$ pytest tests/ -v
...
19 passed, 6 warnings in 1.33s

$ python -m scripts.build_index --catalog-size 500
Indexed 500 items in 86.9 ms (0.174 ms/item)

$ python -m scripts.benchmark_latency --catalog-size 500 --queries 200
catalog_size=500 queries=200
p50=0.46ms  p95=0.49ms  p99=0.54ms  min=0.44ms  max=0.60ms
```

## Known limitations

Full, honest list (embedding quality, synthetic catalog, what latency numbers do/don't cover,
no load testing, index scale ceiling, a benign local BLAS warning explained and ruled out):
[`docs/limitations.md`](docs/limitations.md). Read this before trusting any number above.

## Future improvements

- Swap `ClassicalCVEmbedder` for an OpenCLIP adapter behind the existing `Embedder` protocol.
- Add a Locust/k6 concurrency load test (currently only sequential latency is measured).
- Write the Terraform for the AWS design so it's plan-able, not just documented.
- Swap `VectorIndex`'s sklearn backend for FAISS or OpenSearch once catalog size justifies it.

## Recruiter summary

[`docs/recruiter-guide.md`](docs/recruiter-guide.md) — 30-second pitch and why this is relevant
to Solutions Architect / AI-ML / Cloud Engineer roles.

## Interview talking points

[`docs/interview-questions.md`](docs/interview-questions.md) — honest answers to "is this a
real deep learning model," "how fast is it really," "would this scale," and more.

## Skills demonstrated

API design (FastAPI) · vector search fundamentals · classical computer vision · test-driven
development (19 tests, all passing, real output recorded) · architecture decision records ·
honest technical writing (target vs. measured, documented limitations) · AWS system design ·
cost modeling · CI/CD (GitHub Actions: lint, test, dependency scan) · Docker.
