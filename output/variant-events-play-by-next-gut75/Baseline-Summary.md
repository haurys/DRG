# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with always_event_effect=true, race_cards_path="simulation/variants/race_cards-events-balanced.json", event_play_by_next_turn=true, gut_effort_scale=0.75`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 12 (p10 11, p90 13) | 12 (p10 11, p90 13) | 11 (p10 10, p90 12) |
| Round of last finish, median | 16 (p10 15, p90 19) | 16 (p10 14, p90 17) | 16 (p10 15, p90 18) |
| Total rounds (all finished or DNF), median | 16 (p10 15, p90 19) | 16 (p10 14, p90 17) | 16 (p10 15, p90 18) |
| Gap first→last finisher, mean rounds | 4.7 | 4.0 | 6.2 |
| Finish rate | 94% | 91% | 92% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 12 | failed_gut_check 27 | failed_gut_check 33 |
| Average miles per turn | 1.83 | 1.88 | 1.86 |
| Turns with zero movement | 9% | 8% | 9% |
| Deck reshuffles per race | 1.0 | 2.0 | 3.0 |
| Energy stops per runner | 0.00 | 0.01 | 0.01 |
| Gut Check stops per runner | 1.66 | 1.59 | 1.68 |
| Will uses per runner | 0.97 | 0.97 | 0.97 |
| Pace choices | Easy 46%, Steady 26%, Push 19%, Race 9% | Easy 43%, Steady 26%, Push 20%, Race 11% | Easy 41%, Steady 28%, Push 20%, Race 11% |
| Cards never played | 0 | 0 | 0 |
