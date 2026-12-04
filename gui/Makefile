.PHONY: start stop models test

start:
	docker compose up -d

stop:
	docker compose down

models:
	@echo "Fetching available models..."
	@set -a; [ -f ./env ] && source ./env; set +a; \
	curl -s http://localhost:4000/v1/models \
		-H "Authorization: Bearer $${LITELLM_MASTER_KEY}" | jq .

test:
	@./test.sh
