# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with race_cards_path="simulation/variants/race_cards-coverage.json", aid_remedies_add=["Cold Chills"]`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 11 (p10 10, p90 12) | 10 (p10 10, p90 11) | 10 (p10 9, p90 10) |
| Round of last finish, median | 13 (p10 12, p90 15) | 13 (p10 12, p90 15) | 13 (p10 12, p90 15) |
| Total rounds (all finished or DNF), median | 13 (p10 12, p90 15) | 13 (p10 12, p90 15) | 13 (p10 12, p90 15) |
| Gap first→last finisher, mean rounds | 2.7 | 2.9 | 3.6 |
| Finish rate | 100% | 99% | 98% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 1 | failed_gut_check 4 | failed_gut_check 6 |
| Average miles per turn | 2.14 | 2.24 | 2.27 |
| Turns with zero movement | 9% | 5% | 5% |
| Deck reshuffles per race | 1.0 | 1.8 | 3.0 |
| Energy stops per runner | 0.00 | 0.00 | 0.00 |
| Gut Check stops per runner | 0.17 | 0.12 | 0.18 |
| Will uses per runner | 0.94 | 0.97 | 0.96 |
| Pace choices | Easy 36%, Steady 31%, Push 22%, Race 12% | Easy 37%, Steady 28%, Push 23%, Race 12% | Easy 34%, Steady 29%, Push 23%, Race 13% |
| Cards never played | 0 | 0 | 0 |
