## WBB Box Score CSV Export

Files in this folder:

- `wbb_boxscores_flat.csv`: analysis-ready women’s league player-game box scores joined with game context
- `waterloo_boxscores_flat.csv`: Waterloo-only subset of the flat file
- `waterloo_roster_positions.csv`: Waterloo roster positions and jersey numbers
- `player_game_stats_wbb.csv`: raw women’s player-game stats table
- `games_wbb.csv`: raw women’s games table
- `schedule_wbb.csv`: raw women’s schedule table

Suggested starting point for the lineup project:

- use `waterloo_boxscores_flat.csv` for player-game performance features
- use `waterloo_roster_positions.csv` if you want simple position constraints
- use `wbb_boxscores_flat.csv` if you want league-wide comparison baselines
