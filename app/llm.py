import json
import httpx
from pydantic import ValidationError
from app.settings import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
from app.schemas import ExplanationOut

SYSTEM = "You are an analytics assistant. Output only valid JSON. No markdown."

def build_prompt(game_id: str, home_team: str, away_team: str, home_points: int, away_points: int, candidates: list[dict], raw_stats: dict):
    return {
        "game_id": game_id,
        "score": {"home_team": home_team, "away_team": away_team, "home_points": home_points, "away_points": away_points},
        "candidate_factors": [{"factor": c["factor"], "evidence": c["evidence"]} for c in candidates],
        "raw_stats": raw_stats,
        "output_schema": {
            "game_id": "string",
            "winner": "string",
            "loser": "string",
            "headline": "string",
            "drivers": [{"factor": "string", "evidence": "string", "impact": "high|medium|low", "why_it_matters": "string"}],
            "one_adjustment_for_loser": {"adjustment": "string", "expected_effect": "string"},
            "confidence": "number 0..1"
        }
    }

async def call_llm(payload: dict) -> dict:
    if not (LLM_API_KEY and LLM_BASE_URL and LLM_MODEL):
        raise RuntimeError("LLM env vars not set (LLM_API_KEY, LLM_BASE_URL, LLM_MODEL).")

    url = f"{LLM_BASE_URL.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {LLM_API_KEY}"}

    body = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps(payload)}
        ],
        "temperature": 0.2
    }

    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(url, headers=headers, json=body)
        r.raise_for_status()
        data = r.json()
        text = data["choices"][0]["message"]["content"]
        return json.loads(text)

async def generate_explanation(game_id: str, home_team: str, away_team: str, home_points: int, away_points: int, candidates: list[dict], raw_stats: dict) -> dict:
    prompt_payload = build_prompt(game_id, home_team, away_team, home_points, away_points, candidates, raw_stats)

    out = await call_llm(prompt_payload)
    try:
        valid = ExplanationOut.model_validate(out).model_dump()
        return valid
    except ValidationError:
        fix_payload = {
            "instruction": "Fix the JSON to exactly match the output schema. Output only JSON.",
            "bad_json": out,
            "schema": prompt_payload["output_schema"]
        }
        out2 = await call_llm(fix_payload)
        valid2 = ExplanationOut.model_validate(out2).model_dump()
        return valid2
