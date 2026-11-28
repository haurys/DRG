# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with forecast="random", starting_energy=18, race_cards_path="simulation/variants/race_cards-weather-gear.json"`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 11 (p10 10, p90 12) | 10 (p10 10, p90 11) | 10 (p10 9, p90 11) |
| Round of last finish, median | 14 (p10 12, p90 16) | 13 (p10 12, p90 15) | 13 (p10 12, p90 15) |
| Total rounds (all finished or DNF), median | 14 (p10 12, p90 16) | 13 (p10 12, p90 15) | 13 (p10 12, p90 15) |
| Gap first→last finisher, mean rounds | 3.0 | 3.0 | 3.3 |
| Finish rate | 98% | 99% | 99% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 3 | failed_gut_check 2 | failed_gut_check 4 |
| Average miles per turn | 2.11 | 2.23 | 2.28 |
| Turns with zero movement | 10% | 6% | 5% |
| Deck reshuffles per race | 1.0 | 1.8 | 3.0 |
| Energy stops per runner | 0.00 | 0.00 | 0.00 |
| Gut Check stops per runner | 0.14 | 0.13 | 0.19 |
| Will uses per runner | 0.93 | 0.95 | 0.96 |
| Pace choices | Easy 36%, Steady 31%, Push 22%, Race 11% | Easy 37%, Steady 29%, Push 23%, Race 11% | Easy 35%, Steady 30%, Push 23%, Race 12% |
| Cards never played | 0 | 0 | 0 |
