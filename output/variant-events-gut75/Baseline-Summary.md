# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with always_event_effect=true, race_cards_path="simulation/variants/race_cards-events-balanced.json", gut_effort_scale=0.75`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 11 (p10 11, p90 12) | 11 (p10 10, p90 12) | 10 (p10 9, p90 11) |
| Round of last finish, median | 14 (p10 13, p90 16) | 14 (p10 13, p90 15) | 14 (p10 13, p90 16) |
| Total rounds (all finished or DNF), median | 14 (p10 13, p90 16) | 14 (p10 13, p90 15) | 14 (p10 13, p90 16) |
| Gap first→last finisher, mean rounds | 2.7 | 3.2 | 4.3 |
| Finish rate | 94% | 96% | 96% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 12 | failed_gut_check 12 | failed_gut_check 18 |
| Average miles per turn | 2.04 | 2.11 | 2.16 |
| Turns with zero movement | 4% | 3% | 3% |
| Deck reshuffles per race | 1.0 | 2.0 | 3.0 |
| Energy stops per runner | 0.00 | 0.00 | 0.00 |
| Gut Check stops per runner | 0.19 | 0.21 | 0.18 |
| Will uses per runner | 0.99 | 0.99 | 0.99 |
| Pace choices | Easy 48%, Steady 22%, Push 19%, Race 11% | Easy 45%, Steady 24%, Push 20%, Race 11% | Easy 43%, Steady 23%, Push 21%, Race 12% |
| Cards never played | 0 | 0 | 0 |
