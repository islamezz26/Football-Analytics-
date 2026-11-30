# Project 1 — Shot Map & Passing Network: Argentina vs France, World Cup Final 2022

My first football data analytics project. I analysed the 2022 World Cup Final
(Argentina vs France, 3–3, Argentina won on penalties) using real event data
from **StatsBomb Open Data** (4,407 events), and built a shot map and a passing
network with Python.

## Key findings

1. **Argentina created far more**: 20 shots vs France's 10, with total xG of
   2.76 vs 2.27.
2. **France's xG was misleading**: 1.56 of it came from Mbappé's two penalties
   (0.78 xG each). From open play, Argentina were clearly on top.
3. **Argentina's passing network was decentralised**: the most involved player
   in pass-ends before the first substitution (63') was centre-back
   **Nicolás Otamendi (13.9%)**, ahead of Enzo Fernández (13.3%) and
   Rodrigo De Paul (12.1%). Lionel Messi accounted for only 9.2% — there was
   no single point of failure for France to shut down.

## Outputs

- `outputs/shot_map_final.png` — shot map for both teams (marker size = xG, gold = goal)
- `outputs/passing_network_argentina.png` — Argentina passing network until the first substitution

## How to run

```bash
pip install -r requirements.txt

# download the match data from StatsBomb Open Data (match id 3869685)
curl -O https://raw.githubusercontent.com/statsbomb/open-data/master/data/events/3869685.json
curl -O https://raw.githubusercontent.com/statsbomb/open-data/master/data/lineups/3869685.json
# rename them to events_final.json / lineups_final.json, then:
python project1.py
```

## Tools

Python · pandas · mplsoccer · matplotlib

## Data source

[StatsBomb Open Data](https://github.com/statsbomb/open-data) — free event data,
used with attribution to StatsBomb.

## What's next

Project 2: building an Expected Goals (xG) model from scratch with logistic regression.
