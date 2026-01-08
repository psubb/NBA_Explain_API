def safe_div(a: float, b: float) -> float:
    return a / b if b else 0.0

def efg(fgm: int, fga: int, tpm: int) -> float:
    return safe_div(fgm + 0.5 * tpm, fga)

def ft_rate(fta: int, fga: int) -> float:
    return safe_div(fta, fga)

def compute_candidates(home, away, home_team: str, away_team: str):
    home_efg = efg(home["fgm"], home["fga"], home["tpm"])
    away_efg = efg(away["fgm"], away["fga"], away["tpm"])

    home_ftr = ft_rate(home["fta"], home["fga"])
    away_ftr = ft_rate(away["fta"], away["fga"])

    candidates = []

    candidates.append({
        "factor": "Turnovers",
        "evidence": f"{home_team} {home['turnovers']} TO vs {away_team} {away['turnovers']} TO",
        "home_value": home["turnovers"],
        "away_value": away["turnovers"],
        "higher_is_better_for": "lower"
    })

    candidates.append({
        "factor": "Shot efficiency (eFG%)",
        "evidence": f"{home_team} eFG {home_efg:.3f} vs {away_team} eFG {away_efg:.3f}",
        "home_value": home_efg,
        "away_value": away_efg,
        "higher_is_better_for": "higher"
    })

    candidates.append({
        "factor": "Free throw rate (FTA/FGA)",
        "evidence": f"{home_team} FTr {home_ftr:.3f} vs {away_team} FTr {away_ftr:.3f}",
        "home_value": home_ftr,
        "away_value": away_ftr,
        "higher_is_better_for": "higher"
    })

    candidates.append({
        "factor": "Offensive rebounds",
        "evidence": f"{home_team} OREB {home['oreb']} vs {away_team} OREB {away['oreb']}",
        "home_value": home["oreb"],
        "away_value": away["oreb"],
        "higher_is_better_for": "higher"
    })

    candidates.append({
        "factor": "3PT volume",
        "evidence": f"{home_team} 3PA {home['tpa']} vs {away_team} 3PA {away['tpa']}",
        "home_value": home["tpa"],
        "away_value": away["tpa"],
        "higher_is_better_for": "higher"
    })

    candidates.append({
        "factor": "3PT accuracy",
        "evidence": f"{home_team} 3P {home['tpm']}/{home['tpa']} vs {away_team} 3P {away['tpm']}/{away['tpa']}",
        "home_value": safe_div(home["tpm"], home["tpa"]),
        "away_value": safe_div(away["tpm"], away["tpa"]),
        "higher_is_better_for": "higher"
    })

    return candidates
