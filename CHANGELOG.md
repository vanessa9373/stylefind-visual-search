# Changelog

## [0.1.0] - 2026-08-16

### Added
- Synthetic product catalog generator (`src/catalog.py`)
- Classical CV embedding pipeline (`src/embeddings.py`) — see ADR-001
- In-memory vector index with sklearn NearestNeighbors (`src/index.py`) — see ADR-002
- Metadata filtering + weighted reranking (`src/rerank.py`) — see ADR-003
- FastAPI service: `/search`, `/index/rebuild`, `/health`
- 19 unit + integration tests, all passing
- Latency benchmark script with real measured numbers (not fabricated)
- Docker + docker-compose local deployment
- GitHub Actions CI (lint + test + dependency scan)
- Target AWS multi-region architecture design (not deployed)
- Full documentation set: architecture, model card, cost analysis, limitations, ADRs,
  recruiter guide, interview questions
