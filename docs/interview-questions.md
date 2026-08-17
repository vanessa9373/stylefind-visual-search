# Interview Talking Points

## Likely questions and honest answers

**"Is this using a real deep learning model?"**
No — it uses a classical computer-vision embedding (color histogram + edge density) by
design, documented in ADR-001 and the model card. I chose that so the repo runs for anyone
with zero downloads, no GPU, no API key. The production design uses OpenCLIP, swapped in
behind the same `Embedder` interface — I didn't build that swap, but the seam is there.

**"How fast is it really?"**
Sub-millisecond p99 for the embed→search→filter→rerank path, measured locally at 500 and
5,000 catalog items (`docs/cost-analysis.md`). That number does not include network overhead
or a real embedding model's inference time — I'm explicit that the 350ms figure is a
production target, not something this prototype has proven.

**"Would this scale to a real retail catalog?"**
Not as-is. The vector index is brute-force k-NN — fine at demo scale, not at hundreds of
thousands of items. ADR-002 documents FAISS/OpenSearch as the production swap and why I
didn't build it here (adds a service dependency this demo didn't need to prove the pipeline
design).

**"What was the hardest part?"**
Getting FastAPI's dependency injection working under the Python version available in my dev
environment — `str | None` type hints broke parameter resolution under Python 3.9 at
runtime, even though the syntax is valid Python. I traced it to FastAPI evaluating type
annotations for query parameters at request time, not just at import time, and switched to
`typing.Optional` with a documented ruff exception rather than silently ignoring the failing
tests.

**"What would you change if you had another week?"**
Add the load-testing script (Locust/k6) called out in limitations, swap in a real embedding
model behind the existing `Embedder` protocol, and write the Terraform for the AWS design so
it's plan-able (not applied) rather than just documented.

## Likely recruiter questions

**"Is this deployed anywhere I can click on?"**
No — it's runnable locally via `uvicorn` or Docker in under a minute; there's no hosted demo.
That's a deliberate cost-safety choice (no AWS spend without approval), documented in
`docs/deployment.md`.

**"How long did this take?"**
[Fill in honestly once you know — this file ships with the repo, not a fabricated timeline.]
