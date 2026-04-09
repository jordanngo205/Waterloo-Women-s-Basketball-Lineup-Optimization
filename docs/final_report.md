# MSE 433 Individual Project Report

## Waterloo Warriors Women's Basketball Starting Lineup Optimization

Prepared for MSE 433  
Date: April 6, 2026

## Problem Understanding

This project develops a decision-support model to recommend the Waterloo Warriors women's basketball team's best starting five using only season-long box score data. The practical coaching question is straightforward: given the available roster, which five-player lineup is most likely to maximize expected team performance while still looking like a realistic basketball lineup?

This is not just a player ranking exercise. A strong starting lineup must balance scoring, efficiency, ball-handling, rebounding, and positional fit. If the model only selected the five highest scorers, it could easily return an unrealistic combination with too many guards, too little interior presence, or too much dependence on players who barely play. For that reason, the project is framed as a lineup optimization problem with roster and basketball constraints rather than as a simple top-five list.

The analysis also extends beyond the baseline case. In real team settings, coaches need contingency plans when a starter is unavailable and may also want to adjust their choices for different opponents. Accordingly, the model is re-solved under injury scenarios and opponent-specific scenarios. This makes the project a better representation of Management Engineering decision support under uncertainty.

The available Waterloo dataset contains 265 player-game box score rows across 26 games and 14 players. League-wide women's box score data was also used to construct opponent profiles for the matchup-adjustment step. Because the project uses only box scores, the model is best interpreted as a structured and reproducible recommendation tool rather than a perfect measure of true on-court chemistry or possession-level impact.

## Integration of Skills

This project integrates several Management Engineering skills in one workflow: data analysis, quantitative modeling, optimization, and decision support.

First, statistical thinking was used to convert raw player-game box scores into meaningful season-level indicators. This included aggregating player performance, standardizing metrics with z-scores, and comparing players on a common basis through per-40-minute rates. These steps were necessary because raw box score totals alone are not comparable across players with different minutes and roles.

Second, the project used predictive-style scoring logic to estimate player quality. Rather than attempting a black-box machine learning model with limited Waterloo-only data, the model used an interpretable weighted scoring framework. Offensive value, defensive value, and reliability were each modeled separately, then combined into a final composite score. This kept the methodology transparent and defensible for a sports analytics report.

Third, the final decision stage is an operations research problem. Once each player's composite score is calculated, the task becomes choosing the best feasible five-player combination under lineup constraints. Because the Waterloo roster is small, this was solved exactly through exhaustive enumeration of all feasible five-player combinations rather than with an external solver. This is still an optimization problem: the model systematically evaluates every valid lineup and selects the one with the highest objective value.

Finally, the project emphasizes decision support rather than pure prediction. The same model can be re-run under injuries, limited availability, and opponent-specific adjustments. That scenario analysis is a core Management Engineering contribution because it moves the work from description into actionable planning.

## Methodology Rigor

### Data preparation and feature construction

Each Waterloo player's game-level box scores were aggregated into season-level summaries. The main variables used were points, rebounds, assists, steals, blocks, turnovers, fouls, minutes played, shooting efficiency, and games played. To compare players with different workloads, the model used per-40-minute versions of key counting statistics in addition to eFG% and TS%.

Because these metrics are measured on different scales, each was standardized across the Waterloo roster using z-scores. This ensured that a one-unit increase in one feature had the same interpretation as a one-unit increase in another feature when weights were applied.

### Player scoring model

Three component scores were defined: offensive score, defensive score, and reliability score.

`Offense_i = 0.22 z(TS%) + 0.18 z(eFG%) + 0.25 z(Points/40) + 0.15 z(Assists/40) + 0.10 z(3PM/40) - 0.10 z(Turnovers/40)`

`Defense_i = 0.45 z(Rebounds/40) + 0.25 z(Steals/40) + 0.20 z(Blocks/40) - 0.10 z(Fouls/40)`

`Reliability_i = 0.60 z(Average Minutes) + 0.40 z(Games Played)`

The final player composite score was:

`Composite_i = 0.55 Offense_i + 0.25 Defense_i + 0.20 Reliability_i`

These weights were selected heuristically based on basketball logic and the limitations of box score data. Offense receives the largest share because box scores capture offensive contribution more directly than defensive impact. Within the offensive term, scoring volume and shooting efficiency were emphasized most. The defensive score relies heavily on rebounding because rebounding is one of the more stable defensive proxies available in box scores, while steals and blocks capture disruptive plays. Reliability was included to prevent the model from overvaluing low-minute players with inflated per-minute statistics.

### Starter eligibility and lineup constraints

To avoid unrealistic recommendations, a starter-eligibility screen was applied before optimization. A player was considered starter-eligible if they appeared in at least 15 games and averaged at least 10 minutes per game. Under this rule, 8 Waterloo players were classified as starter-eligible.

The lineup optimizer then evaluated every feasible five-player combination subject to the following hard constraints:

- exactly 5 players must be selected
- at least 2 guards must be selected
- at least 1 forward must be selected
- no more than 4 guards can be selected
- injured players cannot be selected in scenario runs

### Lineup objective

The baseline lineup objective combined total player quality with role-balance bonuses:

`LineupScore = sum(Composite_i) + 0.20 SpacingBonus + 0.20 BallHandlingBonus + 0.15 InteriorBonus + BalanceBonus`

where:

- `SpacingBonus` rewards lineups with strong three-point shooting
- `BallHandlingBonus` rewards lineups with better creation and lower turnover pressure
- `InteriorBonus` rewards lineups with stronger rebounding and inside presence
- `BalanceBonus = 0.15` for a balanced 2-3 or 3-2 guard-forward split

This structure was chosen so the optimizer would not simply choose the five highest composite players if those five created a poor basketball fit.

### Scenario analysis

After solving the baseline problem, the model was re-run under two additional settings.

- Injury scenarios: one baseline starter was removed at a time, followed by selected two-player injury cases.
- Opponent-specific scenarios: the baseline lineup score was adjusted using league-wide opponent tendencies from box scores, such as three-pointers allowed, rebounds allowed, and turnovers forced.

This makes the project more realistic because the best lineup is not always the same when personnel availability or matchup conditions change.

### Limitations

The methodology is intentionally transparent, but it also has clear limitations. Box scores do not capture lineup chemistry, screen-setting, off-ball defense, matchup assignments, or possession-level context. The scoring weights are judgment-based rather than learned from a large training set. As a result, the model should be treated as a structured decision-support framework, not as a causal estimate of true player impact.

## Results and Analysis

### Baseline lineup recommendation

The model's baseline recommended starting lineup was:

- Ghiselle Poblete
- Jaime Newell
- Carina Fiore
- Kymora Stafford
- Simran Lail

This lineup achieved a baseline lineup score of `3.842`, which was the highest among all feasible lineups. The next-best lineup scored `3.694`, so the winning lineup led by `0.148`. That gap is not enormous, but it is large enough to suggest the recommended starting five is not an arbitrary result.

At the player level, Ghiselle Poblete and Jaime Newell were the two strongest anchors in the model. Ghiselle Poblete ranked first overall with a composite score of `0.977`, driven mainly by the highest offensive score in the rotation (`1.307`). Jaime Newell ranked second with a composite score of `0.969`, supported by the strongest defensive score (`1.786`) and the highest reliability score (`0.999`). Together, these two players give the lineup its clearest offensive and interior foundation.

Carina Fiore, Kymora Stafford, and Simran Lail complete the baseline five for different reasons. Carina Fiore adds a second forward and stabilizes the frontcourt. Kymora Stafford contributes a balanced guard profile with positive defensive and reliability scores. Simran Lail had a smaller composite score than the top four, but still remained in the best lineup because of offensive value, guard depth, and lineup fit.

### Comparison to alternative lineups

The top four feasible lineup scores were:

| Rank | Lineup Score | Key Difference from Baseline |
|---|---:|---|
| 1 | 3.842 | Baseline lineup |
| 2 | 3.694 | Olivia Tomlin replaces Simran Lail |
| 3 | 3.658 | Yemi Oladipo replaces Simran Lail |
| 4 | 3.620 | Olivia Tomlin replaces Kymora Stafford |

This shows that the optimizer sees the sixth and seventh players as credible alternatives, but not as clear upgrades over the baseline group. It also suggests that Waterloo's guard rotation has some substitution flexibility, while the top lineup remains fairly stable.

### Injury scenario analysis

Single-injury scenarios showed that Olivia Tomlin was the most common first replacement. She entered the optimal lineup in every single-starter injury case, which suggests she is the team's most reliable next option once the baseline five is disrupted.

The largest drop among single injuries occurred when Jaime Newell was removed. The lineup score fell from `3.842` to `2.782`, a decline of `1.060`. The second-largest drop came when Ghiselle Poblete was removed, with the score falling to `2.999`, a decline of `0.843`. These two results indicate that Newell and Poblete are the most important baseline starters in the current model, with Newell especially difficult to replace because of her rebounding and interior defensive value.

The smallest single-injury decline occurred when Simran Lail was removed. In that case, the replacement lineup scored `3.694`, only `0.148` below baseline. This is informative because it shows the model views the final guard spot as the most replaceable part of the lineup.

Two-player injury scenarios highlight the same pattern more strongly. The most damaging feasible case was the loss of both Ghiselle Poblete and Jaime Newell, which reduced the lineup score to `1.815`, a drop of `2.027` from baseline. By contrast, the loss of Kymora Stafford and Simran Lail still allowed a lineup with score `3.436`, only `0.406` below baseline. This reinforces the conclusion that Waterloo's greatest vulnerability is not overall guard depth but the loss of its top offensive and interior anchors.

### Opponent-specific results

Opponent-adjusted runs were completed for Brock and Toronto Metropolitan. In both cases, the recommended starting five stayed the same as the baseline lineup, but the adjusted lineup scores changed:

- Brock: `3.770`
- Toronto Metropolitan: `3.616`

This result suggests that the baseline lineup is robust across the tested opponents. The matchup adjustments changed the expected quality of the lineup, but not enough to justify changing the recommended five. That is useful from a coaching perspective because it means the baseline starting unit appears stable, while the main effect of the opponent model is to change confidence in the lineup rather than change the lineup itself.

### Overall interpretation

Taken together, the results show that Waterloo's best baseline starting five is relatively clear, but also that lineup value is sensitive to the loss of one or two specific players. The strongest evidence is concentrated around three ideas:

- Ghiselle Poblete is the team's top offensive anchor.
- Jaime Newell is the team's most important interior and defensive anchor.
- Olivia Tomlin is the most consistent first replacement when the baseline group is disrupted.

From a decision-support perspective, this is exactly the kind of output the model should produce. It identifies a recommended starting unit, distinguishes core players from replaceable roles, and quantifies how much lineup quality changes under realistic contingencies.

## Recommendations

The first recommendation is to use the baseline lineup of Ghiselle Poblete, Jaime Newell, Carina Fiore, Kymora Stafford, and Simran Lail as the default starting unit when no injury constraints are present. It had the highest objective value in the model and remained robust against the tested opponent adjustments.

The second recommendation is to treat Olivia Tomlin as the primary contingency starter. She appeared in every single-injury optimal lineup and therefore represents the clearest next option when one of the baseline starters is unavailable.

The third recommendation is to pay special attention to frontcourt depth. The model shows that removing Jaime Newell causes the largest single-player decline, and two-player scenarios involving Newell and another core starter create the sharpest drops in expected lineup quality. This suggests that Waterloo's frontcourt resilience is weaker than its guard resilience.

The fourth recommendation is to present the model as a decision-support tool rather than an automatic decision-maker. Coaching context still matters, especially because the model does not observe defensive assignments, matchup-specific schemes, or possession-level chemistry.

The final recommendation is methodological: future iterations should include a sensitivity analysis on the scoring weights and, if possible, richer data such as starter flags, plus-minus, or play-by-play context. That would strengthen the causal interpretation of the results and help validate whether the chosen weights are driving stable conclusions.

## Appendix

### Key model outputs used in the report

- Baseline best lineup: `outputs/baseline_best_lineup.csv`
- Top feasible lineups: `outputs/top_10_lineups.csv`
- Single-injury scenarios: `outputs/single_injury_scenarios.csv`
- Two-player injury scenarios: `outputs/pair_injury_scenarios.csv`
- Opponent-adjusted lineups: `outputs/opponent_adjusted_lineups.csv`
- Player season summary and component scores: `outputs/player_summary.csv`

### AI usage disclosure

AI tools were used as a writing and development aid in this project. Specifically:

- AI assisted with drafting and editing report language for clarity and structure.
- AI assisted with Python coding support for data processing and lineup optimization logic.
- AI assisted with refactoring, debugging, and organizing output files used for interpretation.

The underlying dataset, computed outputs, and final analytical interpretation were still based on the project data and the modeling choices described above.
