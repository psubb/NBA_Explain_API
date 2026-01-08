from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import engine, Base, get_db
from app import models
from app.schemas import GameIn
from app.factors import compute_candidates
from app.llm import generate_explanation
from app.settings import PROMPT_VERSION, LLM_MODEL

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.post("/games")
def create_game(payload: GameIn, db: Session = Depends(get_db)):
    existing = db.query(models.Game).filter(models.Game.game_id == payload.game_id).first()
    if existing:
        return {"status": "exists", "game_id": payload.game_id}

    game = models.Game(
        game_id=payload.game_id,
        date=payload.date,
        home_team=payload.home_team,
        away_team=payload.away_team,
        home_points=payload.home_stats.points,
        away_points=payload.away_stats.points,
    )
    db.add(game)
    db.flush()

    home = models.TeamGameStats(game_fk=game.id, team=payload.home_team, **payload.home_stats.model_dump())
    away = models.TeamGameStats(game_fk=game.id, team=payload.away_team, **payload.away_stats.model_dump())
    db.add_all([home, away])
    db.commit()

    return {"status": "created", "game_id": payload.game_id}

@app.post("/games/{game_id}/explain")
async def explain_game(game_id: str, db: Session = Depends(get_db)):
    game = db.query(models.Game).filter(models.Game.game_id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    existing = db.query(models.Explanation).filter(models.Explanation.game_fk == game.id).first()
    if existing and existing.prompt_version == PROMPT_VERSION:
        return existing.content

    stats = db.query(models.TeamGameStats).filter(models.TeamGameStats.game_fk == game.id).all()
    if len(stats) != 2:
        raise HTTPException(status_code=400, detail="Missing team stats")

    by_team = {s.team: {
        "points": s.points, "fgm": s.fgm, "fga": s.fga, "tpm": s.tpm, "tpa": s.tpa,
        "ftm": s.ftm, "fta": s.fta, "oreb": s.oreb, "dreb": s.dreb, "turnovers": s.turnovers
    } for s in stats}

    home = by_team[game.home_team]
    away = by_team[game.away_team]

    candidates = compute_candidates(home, away, game.home_team, game.away_team)
    raw_stats = {"home": home, "away": away}

    content = await generate_explanation(
        game_id=game.game_id,
        home_team=game.home_team,
        away_team=game.away_team,
        home_points=game.home_points,
        away_points=game.away_points,
        candidates=candidates,
        raw_stats=raw_stats
    )

    if existing:
        existing.prompt_version = PROMPT_VERSION
        existing.model = LLM_MODEL
        existing.content = content
    else:
        db.add(models.Explanation(
            game_fk=game.id,
            prompt_version=PROMPT_VERSION,
            model=LLM_MODEL,
            content=content
        ))

    db.commit()
    return content

@app.get("/games/{game_id}/explanation")
def get_explanation(game_id: str, db: Session = Depends(get_db)):
    game = db.query(models.Game).filter(models.Game.game_id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    expl = db.query(models.Explanation).filter(models.Explanation.game_fk == game.id).first()
    if not expl:
        raise HTTPException(status_code=404, detail="Explanation not generated yet")

    return expl.content
