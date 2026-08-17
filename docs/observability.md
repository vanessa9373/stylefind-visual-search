# Monitoring and Observability

## Current implementation

- `/health` reports process status and current catalog size — enough to confirm the index is
  built and non-empty.
- Every `/search` response includes `query_latency_ms`, measured server-side around the
  embed→search→filter→rerank path (see `src/main.py`) — a caller can observe latency without
  needing external tooling.
- `/index/rebuild` reports `build_latency_ms` for the same reason.

There is no structured logging, metrics export, or tracing wired up yet in this prototype —
listed here rather than implied by silence.

## Target design for production (not implemented)

- CloudWatch metrics: p50/p95/p99 search latency, index size, reindex duration, error rate,
  emitted per-request via embedded-metrics format from the Lambda/Fargate embedding service.
- Alarms on: search error rate above threshold, reindex pipeline failure, replication lag
  between primary and secondary region vector stores.
- Structured JSON logs with a correlation ID per request, so a single search can be traced
  end-to-end across the embedding service and vector store call.
- X-Ray tracing across API Gateway → embedding service → OpenSearch, to see where latency
  budget is actually spent (this matters especially once a real embedding model replaces the
  classical-CV placeholder — model inference is very likely to dominate the latency budget,
  see `docs/limitations.md`).
