from __future__ import annotations

import argparse
import itertools
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BOX_PATH = PROJECT_ROOT / "data" / "raw" / "waterloo_boxscores_flat.csv"
DEFAULT_ROSTER_PATH = PROJECT_ROOT / "data" / "raw" / "waterloo_roster_positions.csv"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs"

NUMERIC_COLUMNS = [
    "minutes",
    "points",
    "fg_made",
    "fg_attempt",
    "three_made",
    "three_attempt",
    "ft_made",
    "ft_attempt",
    "off_rebounds",
    "def_rebounds",
    "total_rebounds",
    "assists",
    "steals",
    "blocks",
    "turnovers",
    "fouls",
]


def load_data(boxscore_path: Path = DEFAULT_BOX_PATH, roster_path: Path = DEFAULT_ROSTER_PATH) -> tuple[pd.DataFrame, pd.DataFrame]:
    box_scores = pd.read_csv(boxscore_path)
    roster = pd.read_csv(roster_path)

    box_scores["player_name"] = box_scores["player_name"].astype(str).str.strip()
    roster["player_name"] = roster["player_name"].astype(str).str.strip()

    for column in NUMERIC_COLUMNS:
        box_scores[column] = pd.to_numeric(box_scores[column], errors="coerce").fillna(0.0)

    return box_scores, roster


def zscore(series: pd.Series) -> pd.Series:
    std_dev = series.std(ddof=0)
    if pd.isna(std_dev) or std_dev == 0:
        return pd.Series(0.0, index=series.index)
    return (series - series.mean()) / std_dev


def safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    return numerator.div(denominator.replace(0, pd.NA)).fillna(0.0)


def per_20(stat_series: pd.Series, avg_minutes: pd.Series) -> pd.Series:
    return safe_divide(stat_series * 20.0, avg_minutes)


def build_player_summary(box_scores: pd.DataFrame, roster: pd.DataFrame) -> pd.DataFrame:
    total_team_games = box_scores["game_id"].nunique()

    summary = (
        box_scores.groupby("player_name", as_index=False)
        .agg(
            games_played=("game_id", "nunique"),
            avg_minutes=("minutes", "mean"),
            avg_points=("points", "mean"),
            avg_rebounds=("total_rebounds", "mean"),
            avg_assists=("assists", "mean"),
            avg_steals=("steals", "mean"),
            avg_blocks=("blocks", "mean"),
            avg_turnovers=("turnovers", "mean"),
            avg_fouls=("fouls", "mean"),
            total_points=("points", "sum"),
            total_fg_made=("fg_made", "sum"),
            total_fg_attempt=("fg_attempt", "sum"),
            total_three_made=("three_made", "sum"),
            total_three_attempt=("three_attempt", "sum"),
            total_ft_made=("ft_made", "sum"),
            total_ft_attempt=("ft_attempt", "sum"),
        )
    )

    summary = summary.merge(
        roster[["player_name", "jersey_number", "position", "eligibility"]],
        on="player_name",
        how="left",
    )

    summary["position"] = summary["position"].fillna("Unknown")
    summary["availability"] = summary["games_played"] / total_team_games
    summary["points_per_20"] = per_20(summary["avg_points"], summary["avg_minutes"])
    summary["rebounds_per_20"] = per_20(summary["avg_rebounds"], summary["avg_minutes"])
    summary["assists_per_20"] = per_20(summary["avg_assists"], summary["avg_minutes"])
    summary["stocks_per_20"] = per_20(summary["avg_steals"] + summary["avg_blocks"], summary["avg_minutes"])
    summary["turnovers_per_20"] = per_20(summary["avg_turnovers"], summary["avg_minutes"])
    summary["fouls_per_20"] = per_20(summary["avg_fouls"], summary["avg_minutes"])
    summary["three_made_per_20"] = per_20(summary["total_three_made"] / summary["games_played"], summary["avg_minutes"])
    summary["efg_pct"] = safe_divide(
        summary["total_fg_made"] + 0.5 * summary["total_three_made"],
        summary["total_fg_attempt"],
    )
    summary["ts_pct"] = safe_divide(
        summary["total_points"],
        2 * (summary["total_fg_attempt"] + 0.44 * summary["total_ft_attempt"]),
    )

    summary["is_guard"] = summary["position"].str.lower().eq("guard").astype(int)
    summary["is_forward"] = summary["position"].str.lower().isin(["forward", "post", "center"]).astype(int)
    summary["low_minute_flag"] = summary["avg_minutes"] < 8.0

    metric_columns = [
        "points_per_20",
        "rebounds_per_20",
        "assists_per_20",
        "stocks_per_20",
        "turnovers_per_20",
        "fouls_per_20",
        "three_made_per_20",
        "efg_pct",
        "ts_pct",
        "avg_minutes",
        "availability",
    ]

    for column in metric_columns:
        summary[f"{column}_z"] = zscore(summary[column])

    raw_value = (
        0.24 * summary["points_per_20_z"]
        + 0.12 * summary["efg_pct_z"]
        + 0.08 * summary["ts_pct_z"]
        + 0.10 * summary["assists_per_20_z"]
        + 0.08 * summary["three_made_per_20_z"]
        + 0.15 * summary["rebounds_per_20_z"]
        + 0.12 * summary["stocks_per_20_z"]
        - 0.06 * summary["turnovers_per_20_z"]
        - 0.03 * summary["fouls_per_20_z"]
        + 0.01 * summary["avg_minutes_z"]
        + 0.01 * summary["availability_z"]
    )

    minutes_trust = 0.55 + 0.45 * summary["avg_minutes"].clip(lower=0, upper=20) / 20
    availability_trust = 0.60 + 0.40 * summary["availability"].clip(lower=0, upper=1)
    summary["player_value"] = raw_value * minutes_trust * availability_trust

    summary = summary.sort_values("player_value", ascending=False).reset_index(drop=True)
    return summary


def lineup_fit_bonus(lineup: pd.DataFrame) -> float:
    spacing_bonus = lineup["three_made_per_20_z"].nlargest(min(2, len(lineup))).mean()
    creation_bonus = lineup["assists_per_20_z"].max()
    interior_bonus = lineup["rebounds_per_20_z"].max()
    defense_bonus = lineup["stocks_per_20_z"].mean()

    return (
        0.15 * float(spacing_bonus)
        + 0.15 * float(creation_bonus)
        + 0.10 * float(interior_bonus)
        + 0.05 * float(defense_bonus)
    )


def valid_lineup(
    lineup: pd.DataFrame,
    min_guards: int,
    min_forwards: int,
    low_minute_threshold: float,
    max_low_minute_players: int,
) -> bool:
    if len(lineup) != 5:
        return False
    if int(lineup["is_guard"].sum()) < min_guards:
        return False
    if int(lineup["is_forward"].sum()) < min_forwards:
        return False
    if int((lineup["avg_minutes"] < low_minute_threshold).sum()) > max_low_minute_players:
        return False
    return True


def recommend_lineup(
    player_summary: pd.DataFrame,
    injured_players: list[str] | None = None,
    min_guards: int = 2,
    min_forwards: int = 1,
    low_minute_threshold: float = 8.0,
    max_low_minute_players: int = 0,
) -> dict[str, object]:
    injured_players = [name.strip() for name in (injured_players or [])]
    available_players = player_summary[~player_summary["player_name"].isin(injured_players)].copy()

    best_lineup = None
    best_score = None
    best_fit_bonus = None

    for player_names in itertools.combinations(available_players["player_name"].tolist(), 5):
        lineup = available_players[available_players["player_name"].isin(player_names)].copy()
        if not valid_lineup(lineup, min_guards, min_forwards, low_minute_threshold, max_low_minute_players):
            continue

        fit_bonus = lineup_fit_bonus(lineup)
        lineup_score = float(lineup["player_value"].sum()) + fit_bonus

        if best_score is None or lineup_score > best_score:
            best_lineup = lineup.sort_values("player_value", ascending=False).reset_index(drop=True)
            best_score = lineup_score
            best_fit_bonus = fit_bonus

    if best_lineup is None:
        raise ValueError("No valid lineup satisfies the current constraints.")

    return {
        "injured_players": injured_players,
        "lineup": best_lineup,
        "lineup_score": best_score,
        "fit_bonus": best_fit_bonus,
        "total_player_value": float(best_lineup["player_value"].sum()),
    }


def scenario_slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return slug or "scenario"


def build_scenarios(
    player_summary: pd.DataFrame,
    custom_injuries: list[str] | None,
) -> list[dict[str, object]]:
    baseline = recommend_lineup(player_summary)
    baseline_starters = baseline["lineup"]["player_name"].tolist()

    scenarios: list[dict[str, object]] = [{"scenario": "baseline", "injured_players": []}]

    if custom_injuries:
        label = "custom_" + "_".join(scenario_slug(name) for name in custom_injuries)
        scenarios.append({"scenario": label, "injured_players": custom_injuries})
        return scenarios

    for starter in baseline_starters:
        scenarios.append(
            {
                "scenario": f"{scenario_slug(starter)}_out",
                "injured_players": [starter],
            }
        )

    scenarios.append(
        {
            "scenario": "top_two_starters_out",
            "injured_players": baseline_starters[:2],
        }
    )
    return scenarios


def export_results(player_summary: pd.DataFrame, results: list[dict[str, object]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    player_columns = [
        "player_name",
        "position",
        "jersey_number",
        "eligibility",
        "games_played",
        "avg_minutes",
        "avg_points",
        "avg_rebounds",
        "avg_assists",
        "points_per_20",
        "rebounds_per_20",
        "assists_per_20",
        "stocks_per_20",
        "turnovers_per_20",
        "three_made_per_20",
        "efg_pct",
        "ts_pct",
        "availability",
        "player_value",
    ]
    player_summary[player_columns].to_csv(output_dir / "player_scores.csv", index=False)

    lineup_rows = []
    scenario_rows = []

    for result in results:
        lineup = result["lineup"]
        scenario_name = result["scenario"]
        injuries = ", ".join(result["injured_players"]) if result["injured_players"] else "No injuries"

        scenario_rows.append(
            {
                "scenario": scenario_name,
                "injured_players": injuries,
                "lineup_score": round(float(result["lineup_score"]), 4),
                "fit_bonus": round(float(result["fit_bonus"]), 4),
                "total_player_value": round(float(result["total_player_value"]), 4),
                "starters": ", ".join(lineup["player_name"].tolist()),
            }
        )

        for starter_rank, (_, row) in enumerate(lineup.iterrows(), start=1):
            lineup_rows.append(
                {
                    "scenario": scenario_name,
                    "injured_players": injuries,
                    "starter_rank": starter_rank,
                    "player_name": row["player_name"],
                    "position": row["position"],
                    "avg_minutes": round(float(row["avg_minutes"]), 2),
                    "avg_points": round(float(row["avg_points"]), 2),
                    "avg_rebounds": round(float(row["avg_rebounds"]), 2),
                    "avg_assists": round(float(row["avg_assists"]), 2),
                    "player_value": round(float(row["player_value"]), 4),
                }
            )

    pd.DataFrame(lineup_rows).to_csv(output_dir / "recommended_lineups.csv", index=False)
    pd.DataFrame(scenario_rows).to_csv(output_dir / "scenario_summary.csv", index=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Recommend Waterloo WBB starting lineups from box score data.")
    parser.add_argument("--box-scores", type=Path, default=DEFAULT_BOX_PATH, help="Path to Waterloo box score CSV.")
    parser.add_argument("--roster", type=Path, default=DEFAULT_ROSTER_PATH, help="Path to Waterloo roster positions CSV.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="Directory for output CSVs.")
    parser.add_argument("--injured", nargs="*", default=None, help='Optional injured players, e.g. --injured "Jaime Newell"')
    parser.add_argument("--min-guards", type=int, default=2, help="Minimum guards in a valid lineup.")
    parser.add_argument("--min-forwards", type=int, default=1, help="Minimum forwards in a valid lineup.")
    parser.add_argument("--low-minute-threshold", type=float, default=8.0, help="Players below this average minutes threshold count as low-minute players.")
    parser.add_argument("--max-low-minute-players", type=int, default=0, help="Maximum low-minute players allowed in a valid lineup.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    box_scores, roster = load_data(args.box_scores, args.roster)
    player_summary = build_player_summary(box_scores, roster)

    scenarios = build_scenarios(player_summary, args.injured)
    results = []

    for scenario in scenarios:
        lineup_result = recommend_lineup(
            player_summary,
            injured_players=scenario["injured_players"],
            min_guards=args.min_guards,
            min_forwards=args.min_forwards,
            low_minute_threshold=args.low_minute_threshold,
            max_low_minute_players=args.max_low_minute_players,
        )
        lineup_result["scenario"] = scenario["scenario"]
        results.append(lineup_result)

    export_results(player_summary, results, args.output_dir)

    print(f"Saved player scores to: {args.output_dir / 'player_scores.csv'}")
    print(f"Saved lineups to: {args.output_dir / 'recommended_lineups.csv'}")
    print(f"Saved scenario summary to: {args.output_dir / 'scenario_summary.csv'}")

    for result in results:
        starters = ", ".join(result["lineup"]["player_name"].tolist())
        injuries = ", ".join(result["injured_players"]) if result["injured_players"] else "No injuries"
        print()
        print(f"Scenario: {result['scenario']}")
        print(f"Injured players: {injuries}")
        print(f"Lineup score: {result['lineup_score']:.4f}")
        print(f"Starters: {starters}")


if __name__ == "__main__":
    main()
