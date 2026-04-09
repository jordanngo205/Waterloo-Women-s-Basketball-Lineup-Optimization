# Project Brief

## Working title

Box-Score-Based Starting Lineup Optimization for the Waterloo Women's Basketball Team

## Problem statement

Develop a decision-support model that recommends Waterloo's best starting five using box score data, then evaluate how the recommendation changes under injury scenarios.

## Decision objective

Select the five-player lineup that maximizes expected team contribution based on a weighted player-value score derived from box score metrics.

## Suggested formulation

Decision variable:

- `x_i = 1` if player `i` is selected as a starter

Objective:

- maximize `sum(v_i * x_i)` where `v_i` is the player-value score

Hard constraints:

- exactly 5 players must be selected
- injured players must have `x_i = 0`
- at least 2 guards must be selected
- at least 1 forward must be selected
- low-minute players are excluded by default using an average-minutes threshold

## Data used

From Waterloo box score rows:

- minutes
- points
- field goals, threes, free throws
- rebounds
- assists
- steals
- blocks
- turnovers
- fouls
- game count and availability

From roster metadata:

- player position

## Features in the starter model

- scoring volume per 20 minutes
- shooting efficiency using eFG% and TS%
- rebounding per 20 minutes
- assists per 20 minutes
- defensive activity from steals and blocks per 20 minutes
- turnover and foul penalties
- minutes-based trust factor
- availability factor

## Scenario analysis

The starter script evaluates:

- baseline optimal lineup
- one-injury scenarios for each baseline starter
- one sample two-injury scenario

## Limitations to state honestly

- box scores do not capture full on-court chemistry
- the model is descriptive and decision-support-oriented, not causal
- defensive matchup quality is only approximated through box-score proxies
- lineup recommendations depend on the chosen weights and constraints
