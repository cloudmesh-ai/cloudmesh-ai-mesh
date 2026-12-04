.PHONY: help start stop restart status logs logs-postgres health models ui webui ports ports-down clean config-validate shell-litellm

# ---- Config ----
HOME_DIR = $(shell echo ~)
LITELLM_URL := http://localhost:4000
WEBUI_URL   := http://localhost:3000
ENV_FILE = $(HOME_DIR)/.config/litellm/env
COMPOSE     := docker compose --env-file $(ENV_FILE)
LITELLM_MASTER_KEY ?= $(shell grep -E '^LITELLM_MASTER_KEY=' $(ENV_FILE) 2>/dev/null | cut -d= -f2-)

# Tool checks
CURL := $(shell command -v curl >/dev/null 2>&1 && echo curl || echo "")
JQ   := $(shell command -v jq >/dev/null 2>&1 && echo jq || echo "")
SSH  := $(shell command -v ssh >/dev/null 2>&1 && echo ssh || echo "")

# Cross-platform browser opener
ifeq ($(shell uname),Darwin)
    BROWSER := open
else ifneq ($(wildcard /usr/bin/xdg-open),)
    BROWSER := xdg-open
else
    BROWSER := echo
endif

# Optional SSH tunnels - adjust as needed
SSH_HOST_1 := spark
SSH_PORT_1 := 10001:localhost:11434
SSH_HOST_2 := white
SSH_PORT_2 := 10002:localhost:11434

# ---- Helpers ----
define wait_for_litellm
	@echo "Waiting for LiteLLM..."; 	until $(CURL) -fsS $(LITELLM_URL)/health/liveliness >/dev/null 2>&1; do 		sleep 1; 	done; 	echo "LiteLLM is ready."
endef

# ---- Targets ----
help:
	@echo ""
	@echo "LiteLLM"
	@echo ""
	@echo "  make ui              Open LiteLLM Admin UI"
	@echo "  make webui           Open Open WebUI"
	@echo ""
	@echo "  make start           Start LiteLLM + PostgreSQL"
	@echo "  make stop            Stop everything"
	@echo "  make restart         Restart LiteLLM"
	@echo "  make status          Show container status"
	@echo "  make logs            Follow LiteLLM logs"
	@echo "  make logs-postgres   Follow Postgres logs"
	@echo "  make health          Check LiteLLM health"
	@echo "  make models          List registered models"
	@echo "  make ports           Start SSH tunnels for Ollama hosts"
	@echo "  make ports-down      Kill SSH tunnels"
	@echo "  make clean           Down with volumes"
	@echo "  make config-validate Validate compose config"
	@echo "  make shell-litellm   Shell into litellm container"
	@echo ""

start:
	@$(COMPOSE) up -d
	$(call wait_for_litellm)

stop:
	@$(COMPOSE) down

restart:
	@$(COMPOSE) up -d --force-recreate litellm
	$(call wait_for_litellm)

status:
	@$(COMPOSE) ps

logs:
	@$(COMPOSE) logs -f litellm

logs-postgres:
	@$(COMPOSE) logs -f postgres

health:
	@$(CURL) -fsS $(LITELLM_URL)/health/liveliness
	@echo

models:
	@if [ -z "$(JQ)" ]; then echo "jq not found on host"; exit 1; fi
	@if [ -z "$(LITELLM_MASTER_KEY)" ]; then echo "LITELLM_MASTER_KEY not set in environment"; exit 1; fi
	@$(CURL) -fsS $(LITELLM_URL)/v1/models -H "Authorization: Bearer $(LITELLM_MASTER_KEY)" | $(JQ) -r '.data[].id'

ui:
	@$(BROWSER) $(LITELLM_URL)/ui

webui:
	@$(BROWSER) $(WEBUI_URL)

ports:
	@if [ -z "$(SSH)" ]; then echo "ssh not found"; exit 1; fi
	@echo "Starting SSH tunnels..."
	@$(SSH) -fN -L $(SSH_PORT_1) $(SSH_HOST_1)
	@$(SSH) -fN -L $(SSH_PORT_2) $(SSH_HOST_2)
	@echo "Tunnels started."

ports-down:
	@pkill -f "ssh -fN -L $(SSH_PORT_1)" || true
	@pkill -f "ssh -fN -L $(SSH_PORT_2)" || true
	@echo "Tunnels stopped."

clean:
	@$(COMPOSE) down -v

config-validate:
	@$(COMPOSE) config

shell-litellm:
	@$(COMPOSE) exec litellm /bin/sh
