# DRG Baseline Simulation Summary

Config: `simulation/config-working-candidate.json with forecast="random", forecast_weather_every=2, race_cards_path="simulation/variants/race_cards-weather-gear.json"`; player_count and seed set in memory. Seeds 1001–1050 at every player count.

| Metric | 4 players | 6 players | 8 players |
|---|---|---|---|
| Races completed / errors | 50 / 0 | 50 / 0 | 50 / 0 |
| Round of first finish, median | 11 (p10 10, p90 12) | 11 (p10 10, p90 12) | 10 (p10 9, p90 11) |
| Round of last finish, median | 14 (p10 13, p90 16) | 14 (p10 12, p90 15) | 13 (p10 13, p90 15) |
| Total rounds (all finished or DNF), median | 14 (p10 13, p90 16) | 14 (p10 12, p90 15) | 13 (p10 13, p90 15) |
| Gap first→last finisher, mean rounds | 3.0 | 2.9 | 3.3 |
| Finish rate | 100% | 99% | 98% |
| Races with no finisher | 0 | 0 | 0 |
| DNF reasons | failed_gut_check 1 | failed_gut_check 2 | failed_gut_check 7 |
| Average miles per turn | 2.09 | 2.18 | 2.21 |
| Turns with zero movement | 7% | 4% | 4% |
| Deck reshuffles per race | 1.0 | 1.9 | 3.0 |
| Energy stops per runner | 0.00 | 0.00 | 0.00 |
| Gut Check stops per runner | 0.12 | 0.12 | 0.15 |
| Will uses per runner | 0.98 | 0.99 | 0.98 |
| Pace choices | Easy 44%, Steady 28%, Push 17%, Race 11% | Easy 44%, Steady 26%, Push 18%, Race 11% | Easy 40%, Steady 29%, Push 18%, Race 13% |
| Cards never played | 0 | 0 | 0 |
