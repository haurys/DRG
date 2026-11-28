# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with forecast="random", starting_energy=20, race_cards_path="simulation/variants/race_cards-weather-gear.json"`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 11 (p10 10, p90 11) | 10 (p10 9, p90 11) | 10 (p10 9, p90 10) |
| Round of last finish, median | 13 (p10 12, p90 16) | 13 (p10 12, p90 14) | 13 (p10 12, p90 15) |
| Total rounds (all finished or DNF), median | 13 (p10 12, p90 16) | 13 (p10 12, p90 14) | 13 (p10 12, p90 16) |
| Gap first→last finisher, mean rounds | 3.0 | 3.2 | 3.6 |
| Finish rate | 98% | 100% | 98% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 3 | failed_gut_check 1 | failed_gut_check 6 |
| Average miles per turn | 2.17 | 2.29 | 2.32 |
| Turns with zero movement | 10% | 6% | 6% |
| Deck reshuffles per race | 1.0 | 1.5 | 2.9 |
| Energy stops per runner | 0.00 | 0.00 | 0.00 |
| Gut Check stops per runner | 0.20 | 0.20 | 0.23 |
| Will uses per runner | 0.88 | 0.90 | 0.91 |
| Pace choices | Easy 32%, Steady 31%, Push 25%, Race 12% | Easy 33%, Steady 29%, Push 27%, Race 12% | Steady 31%, Easy 30%, Push 27%, Race 13% |
| Cards never played | 0 | 0 | 0 |
