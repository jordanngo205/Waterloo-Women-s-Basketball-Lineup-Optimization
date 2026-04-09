# Waterloo WBB Lineup Optimization Starter

This workspace is a clean starting point for the MSE 433 individual project. It uses only the exported women's league box score CSVs and avoids Synergy data.

## What this starter does

- builds a season summary for each Waterloo player
- scores players with a transparent box-score-based value model
- recommends a starting five under simple basketball constraints
- reruns the lineup under injury scenarios
- writes analysis-ready CSV outputs you can use in a report or notebook

## Quick start

```bash
python3 -m pip install -r requirements.txt
python3 src/lineup_optimizer.py
python3 src/lineup_optimizer.py --injured "Jaime Newell" "Ghiselle Poblete"
```

The script writes these files into `outputs/`:

- `player_scores.csv`
- `recommended_lineups.csv`
- `scenario_summary.csv`

## Core modeling assumptions

- choose exactly 5 starters
- injured players cannot be selected
- require at least 2 guards
- require at least 1 forward
- exclude low-minute players by default using an 8-minute threshold

The low-minute rule is there to stop unrealistic lineups built around players who barely played. You can loosen it from the command line if you want to test more aggressive scenarios.

## Folder layout

- `data/raw/`: links to the exported box score CSVs already in this project
- `data/processed/`: space for cleaned intermediate tables
- `docs/project_brief.md`: short project framing for the report
- `notebooks/01_lineup_starter.ipynb`: starter notebook
- `src/lineup_optimizer.py`: main analysis script
- `outputs/`: exported results from the script

## Next extensions

- compare Waterloo players to league averages from `data/raw/wbb_boxscores_flat.csv`
- add opponent-specific weights based on opponent rebounding, turnovers, or three-point volume
- test sensitivity by changing the player-value weights and lineup constraints
