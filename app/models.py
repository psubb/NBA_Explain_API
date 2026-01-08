import uuid
from sqlalchemy import String, Integer, Date, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

class Game(Base):
    __tablename__ = "games"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    game_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    date: Mapped[str] = mapped_column(String)
    home_team: Mapped[str] = mapped_column(String)
    away_team: Mapped[str] = mapped_column(String)
    home_points: Mapped[int] = mapped_column(Integer)
    away_points: Mapped[int] = mapped_column(Integer)

    team_stats = relationship("TeamGameStats", back_populates="game", cascade="all, delete-orphan")
    explanation = relationship("Explanation", back_populates="game", cascade="all, delete-orphan", uselist=False)

class TeamGameStats(Base):
    __tablename__ = "team_game_stats"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    game_fk: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("games.id", ondelete="CASCADE"), index=True)
    team: Mapped[str] = mapped_column(String, index=True)

    points: Mapped[int] = mapped_column(Integer)
    fgm: Mapped[int] = mapped_column(Integer)
    fga: Mapped[int] = mapped_column(Integer)
    tpm: Mapped[int] = mapped_column(Integer)
    tpa: Mapped[int] = mapped_column(Integer)
    ftm: Mapped[int] = mapped_column(Integer)
    fta: Mapped[int] = mapped_column(Integer)
    oreb: Mapped[int] = mapped_column(Integer)
    dreb: Mapped[int] = mapped_column(Integer)
    turnovers: Mapped[int] = mapped_column(Integer)

    game = relationship("Game", back_populates="team_stats")

    __table_args__ = (UniqueConstraint("game_fk", "team", name="uq_game_team"),)

class Explanation(Base):
    __tablename__ = "explanations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    game_fk: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("games.id", ondelete="CASCADE"), unique=True, index=True)
    prompt_version: Mapped[str] = mapped_column(String)
    model: Mapped[str] = mapped_column(String)
    content: Mapped[dict] = mapped_column(JSONB)

    game = relationship("Game", back_populates="explanation")
