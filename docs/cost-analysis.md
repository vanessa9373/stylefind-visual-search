# Cost Analysis

**Estimate date:** 2026-08-16. AWS us-east-1 list pricing at time of writing; not a quote,
not verified against an actual bill (nothing is deployed). Re-verify current pricing before
relying on this for a real decision.

## Local demo cost

$0. Runs entirely on a laptop or in the provided Docker container. No cloud resources, no
API calls to paid services.

## Measured local performance (inputs to the cost model below)

Reproduce with `python -m scripts.benchmark_latency --catalog-size <N> --queries 200`:

| Catalog size | p50 | p95 | p99 |
|---|---|---|---|
| 500 items | 0.46 ms | 0.49 ms | 0.54 ms |
| 5,000 items | 0.60 ms | 0.65 ms | 0.71 ms |

Index build: 500 items in 86.9 ms (0.174 ms/item), via `python -m scripts.build_index`.

**Important caveat:** these numbers measure the classical-CV embedding + sklearn k-NN +
filter + rerank path only, in-process, single-threaded, no network. They do **not** include
HTTP overhead, image upload/decode over a network, or a real deep-learning embedding model's
inference time. A production OpenCLIP-based embedding step on CPU typically costs tens to
low-hundreds of milliseconds per image, not fractions of a millisecond — these local numbers
are evidence the *index/filter/rerank logic* is not the bottleneck, not evidence the 350ms
production target is met. See `docs/limitations.md`.

## Target AWS deployment — rough monthly range (design-stage estimate, not deployed)

Assumptions: 50,000 searches/month, 100,000-item catalog, single primary region + one
secondary region for the vector store replica (not full active-active).

| Component | Assumption | Est. monthly cost |
|---|---|---|
| OpenSearch (k-NN), 3-node primary | `t3.medium.search` x3 | ~$200–260 |
| OpenSearch, secondary region replica | same sizing | ~$200–260 |
| Fargate embedding service | 2 tasks, 1 vCPU/2GB, always-on | ~$60–90 |
| RDS PostgreSQL (metadata), Multi-AZ | `db.t3.medium` | ~$120–150 |
| S3 (catalog images) | ~50GB + requests | ~$5–10 |
| CloudFront + API Gateway | 50k requests/month | ~$5–15 |
| Data transfer (cross-region replication) | small at this scale | ~$5–20 |
| **Total** | | **~$595–805/month** |

This does **not** include a GPU-backed inference tier — if OpenCLIP inference needs GPU for
latency reasons at higher volume, add a `g4dn.xlarge`-class instance or endpoint, roughly
$400–550/month on-demand, which would need explicit approval before provisioning per this
project's cost-safety rules.

## Cleanup / destroy

Not applicable — nothing is deployed. If this design is ever provisioned, `terraform destroy`
per environment plus manual OpenSearch domain deletion (OpenSearch domains are not always
fully torn down by `destroy` if deletion protection is enabled) would be the teardown path.
