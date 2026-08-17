.PHONY: install test lint run docker-up bench index

install:
	pip install -r requirements.txt

test:
	pytest tests/ -v

lint:
	ruff check src tests scripts

run:
	uvicorn src.main:app --reload

docker-up:
	docker compose up --build

bench:
	python -m scripts.benchmark_latency --catalog-size 500 --queries 200

index:
	python -m scripts.build_index --catalog-size 500
