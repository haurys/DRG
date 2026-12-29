# Third-pass per-card comparison, 100 races each at 6 players
V=simulation/variants; A='--set ai_slot_value=true'; R='--races 100'; O=output/card-use
python tools/card_use.py --cards $V/race_cards-bolts-v2.json $R --output $O/v2.json
python tools/card_use.py --cards $V/race_cards-bolts-v2.json $R $A --output $O/v2-ai.json
python tools/card_use.py --cards $V/race_cards-bolts-v2.json $R $A --set 'long_run_extra_paces=["Push"]' --output $O/longrun-push.json
python tools/card_use.py --cards $V/race_cards-v3-longrun2.json $R $A --output $O/longrun-2bolts.json
python tools/card_use.py --cards $V/race_cards-v3-cheap-gear.json $R $A --output $O/cheap-gear.json
python tools/card_use.py --cards $V/race_cards-bolts-v2.json $R $A --set react_prevent=true --output $O/react.json
python tools/card_use.py --cards $V/race_cards-v3-effort6.json $R $A --output $O/effort6.json
python tools/card_use.py --cards $V/race_cards-v3-combined.json $R $A --output $O/combined.json
