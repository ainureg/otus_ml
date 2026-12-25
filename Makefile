IMAGE ?= otus-credit-api:local
CONTAINER ?= otus-credit-api
PORT ?= 8000

.PHONY: build run shell

build:
	docker build -t $(IMAGE) .

run:
	docker run --rm --name $(CONTAINER) -p 127.0.0.1:$(PORT):8000 $(IMAGE)

shell:
	docker exec -it $(CONTAINER) sh
