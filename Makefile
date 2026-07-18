PY := PYTHONPATH=. .venv/bin/python
UVICORN := PYTHONPATH=. .venv/bin/uvicorn

.PHONY: dev seed seed-me train tunnel check up webhook contract test

up:
	docker compose up -d --wait

dev: up
	$(UVICORN) app.main:app --reload --host 0.0.0.0 --port 8000

seed:
	curl -s -X POST http://localhost:8000/demo/seed | $(PY) -m json.tool

# Fill the real user's (id 11) missing wearable metrics with healthy synthetic data
seed-me:
	docker cp scripts/seed_missing_metrics.py ai_exchange_healthcare-app-1:/app/scripts/
	docker exec ai_exchange_healthcare-app-1 python scripts/seed_missing_metrics.py --user-id 11

train:
	.venv/bin/modal run training/train.py

tunnel:
	~/.local/bin/cloudflared tunnel --url http://localhost:8000

webhook:
	$(PY) scripts/update_twilio_webhook.py

contract:
	$(PY) scripts/export_contract.py

check:
	$(PY) scripts/demo_check.py

# Fast in-process gate: unit tests everywhere + integration tests against a
# separate beacon_test DB (needs `make up`). Complements `make check` (live stack).
test: up
	$(PY) -m pytest
