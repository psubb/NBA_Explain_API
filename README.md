# NBA Game Explanation API

A FastAPI backend that generates **schema-validated, data-grounded NBA game explanations** from team box-score data using LLMs.

The system computes deterministic statistical drivers (e.g. turnovers, shot efficiency, free-throw rate) and uses an LLM only to interpret those grounded factors, with results cached in PostgreSQL.

---

## Tech Stack
- FastAPI
- SQLAlchemy
- PostgreSQL
- OpenAI (gpt-4o-mini)
- Docker Compose

---

## Core Concepts
- Structured ingestion of team-level NBA box-score data
- Deterministic factor computation to ground LLM output
- Strict JSON schema validation with Pydantic
- Persistent caching of explanations to avoid redundant LLM calls

---

## Running Locally

### Start Postgres
```bash
docker compose up
```

### Ingest sample data
```bash
python -m scripts.ingest_csv
```

### Run the API
```bash
uvicorn app.main:app --reload
```

---

## Example Endpoint
Generate and cache an explanation for a game:
```bash
POST /games/{game_id}/explain
```

Repeated calls return cached results from PostgreSQL.
