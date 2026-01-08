from pydantic import BaseModel, Field
from typing import Literal, List

class TeamStatsIn(BaseModel):
    points: int
    fgm: int
    fga: int
    tpm: int
    tpa: int
    ftm: int
    fta: int
    oreb: int
    dreb: int
    turnovers: int

class GameIn(BaseModel):
    game_id: str
    date: str
    home_team: str
    away_team: str
    home_stats: TeamStatsIn
    away_stats: TeamStatsIn

class Driver(BaseModel):
    factor: str
    evidence: str
    impact: Literal["high", "medium", "low"]
    why_it_matters: str

class Adjustment(BaseModel):
    adjustment: str
    expected_effect: str

class ExplanationOut(BaseModel):
    game_id: str
    winner: str
    loser: str
    headline: str
    drivers: List[Driver] = Field(min_length=2, max_length=5)
    one_adjustment_for_loser: Adjustment
    confidence: float = Field(ge=0.0, le=1.0)
