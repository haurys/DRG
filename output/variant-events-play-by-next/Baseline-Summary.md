# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with always_event_effect=true, race_cards_path="simulation/variants/race_cards-events-balanced.json", event_play_by_next_turn=true`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 13 (p10 12, p90 15) | 12 (p10 11, p90 13) | 12 (p10 10, p90 13) |
| Round of last finish, median | 16 (p10 15, p90 18) | 16 (p10 15, p90 18) | 16 (p10 15, p90 18) |
| Total rounds (all finished or DNF), median | 16 (p10 15, p90 18) | 17 (p10 15, p90 18) | 17 (p10 15, p90 18) |
| Gap first→last finisher, mean rounds | 3.4 | 3.9 | 4.5 |
| Finish rate | 82% | 81% | 79% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 36 | failed_gut_check 56 | failed_gut_check 84 |
| Average miles per turn | 1.75 | 1.76 | 1.78 |
| Turns with zero movement | 14% | 13% | 13% |
| Deck reshuffles per race | 1.0 | 2.0 | 3.0 |
| Energy stops per runner | 0.01 | 0.01 | 0.00 |
| Gut Check stops per runner | 2.40 | 2.43 | 2.37 |
| Will uses per runner | 0.95 | 0.95 | 0.96 |
| Pace choices | Easy 40%, Steady 29%, Push 21%, Race 10% | Easy 40%, Steady 28%, Push 21%, Race 11% | Easy 37%, Steady 29%, Push 22%, Race 11% |
| Cards never played | 0 | 0 | 0 |
