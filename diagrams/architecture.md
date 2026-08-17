# Diagrams

## High-level architecture (target AWS design — not deployed)

```mermaid
flowchart LR
    User[Customer] -->|upload image| CF[CloudFront]
    CF --> APIGW[API Gateway]
    APIGW --> Embed[Embedding Service<br/>Lambda / Fargate]
    Embed --> VDB[(Vector Store<br/>OpenSearch k-NN)]
    Embed --> Meta[(Metadata DB<br/>PostgreSQL / RDS)]
    VDB --> Rerank[Rerank Service]
    Meta --> Rerank
    Rerank --> APIGW
    APIGW --> User

    Catalog[Catalog Updates] --> Indexer[Reindex Pipeline<br/>Lambda / Step Functions]
    Indexer --> VDB
    Indexer --> Meta

    subgraph Region A - primary
    APIGW
    Embed
    VDB
    Meta
    Rerank
    end

    subgraph Region B - secondary read replica
    VDB2[(Vector Store replica)]
    Meta2[(Metadata replica)]
    end

    VDB -.async replication.-> VDB2
    Meta -.async replication.-> Meta2
```

## What's actually implemented locally (this repo, today)

```mermaid
flowchart LR
    Client[Test client / curl] -->|POST /search, image bytes| API[FastAPI app<br/>src/main.py]
    API --> Embedder[ClassicalCVEmbedder<br/>src/embeddings.py]
    Embedder --> Index[VectorIndex<br/>sklearn NearestNeighbors<br/>src/index.py]
    Index --> Filter[filter_candidates<br/>src/rerank.py]
    Filter --> Rerank[rerank<br/>src/rerank.py]
    Rerank --> API
    API --> Client

    Startup[App startup / lifespan] --> Catalog[generate_catalog<br/>src/catalog.py]
    Catalog --> Embedder
    Catalog --> Index
```

## Sequence: a single search request (as implemented)

```mermaid
sequenceDiagram
    participant C as Client
    participant A as FastAPI (/search)
    participant E as ClassicalCVEmbedder
    participant I as VectorIndex
    participant R as rerank.py

    C->>A: POST /search (image, category?, price range?)
    A->>A: validate image (PIL.Image.open)
    alt invalid image
        A-->>C: 400 Invalid image
    else valid image
        A->>E: embed(image)
        E-->>A: 50-dim vector
        A->>I: search(vector, k=50)
        I-->>A: candidate (id, similarity) pairs
        A->>R: filter_candidates(candidates, filters)
        R-->>A: filtered candidates
        A->>R: rerank(filtered, category_hint, top_k)
        R-->>A: top-10 scored results
        A-->>C: 200 SearchResponse
    end
```

## Trust boundary (target AWS design)

```mermaid
flowchart TB
    subgraph Public
    User
    end
    subgraph "AWS account - public edge"
    CF[CloudFront + WAF]
    APIGW[API Gateway]
    end
    subgraph "AWS account - private subnets"
    Embed[Embedding service]
    VDB[(Vector store)]
    Meta[(Metadata DB)]
    end
    User -->|HTTPS| CF --> APIGW -->|VPC link| Embed
    Embed --> VDB
    Embed --> Meta
```
