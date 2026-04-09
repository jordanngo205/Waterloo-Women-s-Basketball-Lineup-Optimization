# Data Notes

`data/raw/` contains symbolic links to the CSV exports already stored in `analysis_exports/wbb_boxscore_csv/`.

Files currently linked:

- `waterloo_boxscores_flat.csv`: Waterloo-only player-game box scores
- `waterloo_roster_positions.csv`: Waterloo roster positions
- `wbb_boxscores_flat.csv`: full women's league flat player-game table
- `games_wbb.csv`: raw game table
- `player_game_stats_wbb.csv`: raw player-game table
- `schedule_wbb.csv`: raw schedule table

The starter optimizer uses only:

- `data/raw/waterloo_boxscores_flat.csv`
- `data/raw/waterloo_roster_positions.csv`

The full league file is kept here for later benchmark or opponent-specific work.
