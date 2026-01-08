import csv
from app.db import SessionLocal, engine, Base
from app import models

Base.metadata.create_all(bind=engine)

def upsert_game(db, row):
    game = db.query(models.Game).filter(models.Game.game_id == row["game_id"]).first()
    if game:
        return

    home_team = row["home_team"]
    away_team = row["away_team"]

    game = models.Game(
        game_id=row["game_id"],
        date=row["date"],
        home_team=home_team,
        away_team=away_team,
        home_points=int(row["home_points"]),
        away_points=int(row["away_points"]),
    )
    db.add(game)
    db.flush()

    home_stats = models.TeamGameStats(
        game_fk=game.id,
        team=home_team,
        points=int(row["home_points"]),
        fgm=int(row["home_fgm"]),
        fga=int(row["home_fga"]),
        tpm=int(row["home_tpm"]),
        tpa=int(row["home_tpa"]),
        ftm=int(row["home_ftm"]),
        fta=int(row["home_fta"]),
        oreb=int(row["home_oreb"]),
        dreb=int(row["home_dreb"]),
        turnovers=int(row["home_turnovers"]),
    )

    away_stats = models.TeamGameStats(
        game_fk=game.id,
        team=away_team,
        points=int(row["away_points"]),
        fgm=int(row["away_fgm"]),
        fga=int(row["away_fga"]),
        tpm=int(row["away_tpm"]),
        tpa=int(row["away_tpa"]),
        ftm=int(row["away_ftm"]),
        fta=int(row["away_fta"]),
        oreb=int(row["away_oreb"]),
        dreb=int(row["away_dreb"]),
        turnovers=int(row["away_turnovers"]),
    )

    db.add_all([home_stats, away_stats])

def main():
    db = SessionLocal()
    try:
        with open("data/games.csv", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                upsert_game(db, row)
        db.commit()
        print("Ingest complete.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
