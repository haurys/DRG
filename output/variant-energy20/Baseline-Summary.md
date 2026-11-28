# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with starting_energy=20`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 10 (p10 9, p90 11) | 10 (p10 9, p90 10) | 9 (p10 9, p90 10) |
| Round of last finish, median | 13 (p10 12, p90 15) | 13 (p10 12, p90 15) | 13 (p10 11, p90 14) |
| Total rounds (all finished or DNF), median | 13 (p10 12, p90 16) | 13 (p10 12, p90 15) | 13 (p10 11, p90 14) |
| Gap first→last finisher, mean rounds | 3.2 | 3.3 | 3.4 |
| Finish rate | 98% | 100% | 99% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 3 | none | failed_gut_check 3 |
| Average miles per turn | 2.23 | 2.34 | 2.40 |
| Turns with zero movement | 9% | 6% | 5% |
| Deck reshuffles per race | 1.0 | 1.4 | 2.8 |
| Energy stops per runner | 0.00 | 0.00 | 0.00 |
| Gut Check stops per runner | 0.21 | 0.20 | 0.23 |
| Will uses per runner | 0.76 | 0.79 | 0.82 |
| Pace choices | Steady 33%, Push 27%, Easy 27%, Race 13% | Steady 32%, Push 28%, Easy 28%, Race 13% | Steady 31%, Push 29%, Easy 26%, Race 14% |
| Cards never played | 0 | 0 | 0 |
