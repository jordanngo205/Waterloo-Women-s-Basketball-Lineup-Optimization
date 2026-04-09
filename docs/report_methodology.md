# Report Methodology

## Recommended Description

This project developed a box-score-based lineup optimization model for the Waterloo Warriors women's basketball team. The goal was to identify the starting lineup that maximized expected team performance using only season-long player box-score data, then re-run the model under injury and opponent-specific scenarios. The dataset used consisted of Waterloo player-game box scores and league-wide women's box scores exported from U Sports game reports.

Each Waterloo player's game-level statistics were aggregated into season-level summaries. From those summaries, both volume and efficiency measures were calculated, including points per game, rebounds per game, assists per game, steals per game, blocks per game, turnovers per game, points per 40 minutes, rebounds per 40 minutes, assists per 40 minutes, field-goal percentage, three-point percentage, effective field-goal percentage (eFG%), true shooting percentage (TS%), and assist-to-turnover ratio. Per-40-minute rates were included so that players with different minute loads could be compared on a common scale.

To make metrics with different units comparable, each player metric was standardized across the Waterloo roster using z-scores. Three component scores were then created:

- Offensive score
- Defensive score
- Reliability score

The offensive score was defined as:

`Offense_i = 0.22 z(TS%) + 0.18 z(eFG%) + 0.25 z(Points/40) + 0.15 z(Assists/40) + 0.10 z(3PM/40) - 0.10 z(Turnovers/40)`

The defensive score was defined as:

`Defense_i = 0.45 z(Rebounds/40) + 0.25 z(Steals/40) + 0.20 z(Blocks/40) - 0.10 z(Fouls/40)`

The reliability score was defined as:

`Reliability_i = 0.60 z(Average Minutes) + 0.40 z(Games Played)`

The final player composite score was:

`Composite_i = 0.55 Offense_i + 0.25 Defense_i + 0.20 Reliability_i`

To avoid unrealistic results caused by small-sample bench performances, a starter-eligibility screen was applied before optimization. A player was considered starter-eligible if they had appeared in at least 15 games and averaged at least 10 minutes per game. If injuries reduced the eligible pool below five players, the model fell back to the full available roster.

The lineup optimization stage evaluated every feasible 5-player lineup. A lineup was feasible if it satisfied the following constraints:

- exactly 5 players
- at least 2 guards
- at least 1 forward
- no more than 4 guards

Because the Waterloo roster is small, the optimization was solved by exhaustive enumeration rather than by an external solver. This means every possible 5-player combination was scored and the highest-scoring feasible lineup was selected. This approach is exact for a small roster and avoids unnecessary modeling complexity.

The lineup objective function was:

`LineupScore = sum(Composite_i) + 0.20 SpacingBonus + 0.20 BallHandlingBonus + 0.15 InteriorBonus + BalanceBonus`

where:

- `SpacingBonus` was the average of the two strongest spacing metrics in the lineup
- `BallHandlingBonus` was the average of the two strongest ball-handling metrics in the lineup
- `InteriorBonus` was the average of the two strongest interior metrics in the lineup
- `BalanceBonus = 0.15` if the lineup had a balanced 2-3 or 3-2 guard-forward split, and `0` otherwise

The supporting player role metrics were:

- `Spacing_i = 0.60 z(3PM/40) + 0.40 z(3P%)`
- `BallHandling_i = 0.55 z(Assists/40) - 0.45 z(Turnovers/40)`
- `Interior_i = 0.75 z(Rebounds/40) + 0.25 z(Blocks/40)`

Injury scenarios were modeled by removing unavailable players from the feasible set and solving the same lineup optimization problem again. Single-player injury scenarios were run for each recommended starter, and two-player injury scenarios were also generated.

Opponent-specific adjustments were based only on league box-score tendencies. For each opponent, league-wide team-game box scores were aggregated to estimate what that opponent typically allowed or forced, including opponent points, rebounds, assists, three-pointers made, field-goal percentage, and turnovers. These opponent tendencies were also converted to z-scores across the league. The baseline lineup score was then adjusted by rewarding lineups that fit the opponent profile. For example, lineups with stronger spacing were rewarded more against opponents that allowed a higher-than-average number of three-pointers, and lineups with stronger ball-handling were rewarded more against opponents that forced more turnovers.

This method should be presented as a box-score-based decision-support model rather than as a perfect estimate of true on-court lineup impact. It does not directly capture lineup chemistry, possession-level matchup quality, play-type tendencies, or defensive assignments. However, it provides a structured and reproducible way to recommend a starting lineup and evaluate contingency plans using the data that was available.

## Shorter Report Version

We developed a box-score-based lineup optimization model for the Waterloo Warriors women's basketball team using season-long player-game statistics scraped from U Sports game reports. Player performance was summarized through both per-game and per-40-minute metrics, along with shooting efficiency measures such as eFG% and TS%. These measures were standardized across the Waterloo roster using z-scores and combined into offensive, defensive, and reliability component scores. A final composite player score was then used within an exhaustive search over every feasible 5-player lineup, subject to simple position-balance constraints. The best lineup was defined as the feasible five-player combination with the highest total lineup score after accounting for individual player quality and lineup-level bonuses for spacing, ball-handling, and interior presence. Injury scenarios were handled by removing unavailable players and re-running the same optimization, while opponent-specific scenarios were modeled by adjusting lineup scores using league-wide box-score tendencies such as opponent three-pointers allowed, rebounds allowed, and turnovers forced.

## Current Result Snapshot

- Baseline recommended lineup: Ghiselle Poblete, Jaime Newell, Carina Fiore, Kymora Stafford, and Simran Lail
- First replacement in most single-injury scenarios: Olivia Tomlin
- In the current run, Brock and Toronto Metropolitan changed the lineup score but did not change the recommended five
