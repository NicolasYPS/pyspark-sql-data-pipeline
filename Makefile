IMAGE := pyspark-sql-pipeline:latest
CONTAINER := pyspark-pipeline

build:
\tdocker build -t $(IMAGE) .

run:
\tdocker run --rm --name $(CONTAINER) \
\t  -v $(PWD)/data:/app/data:ro \
\t  -v $(PWD)/sql:/app/sql:ro \
\t  -v $(PWD)/outputs:/app/outputs \
\t  -v $(PWD)/src:/app/src:ro \
\t  $(IMAGE)

compose-up:
\tdocker compose up --build

compose-down:
\tdocker compose down
