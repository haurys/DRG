"""Printed card text: five words at most, and Weather Shell matches what it prints."""
import re
import unittest
from pathlib import Path

from engine.simulate import load_json

CARDS = load_json(Path(__file__).resolve().parents[1] / 'simulation/variants/race_cards-draft.json')


class CardText(unittest.TestCase):
    def test_five_words_at_most(self):
        for card in CARDS:
            self.assertLessEqual(len(re.findall("[A-Za-z][A-Za-z'-]*", card['effect_text'])), 5, card['title'])

    def test_shorter_condition_names_are_printed_everywhere(self):
        self.assertEqual({c['title']: c['printed_title'] for c in CARDS if c['title'] != c['printed_title']},
                         {'Cold Chills': 'Chills', 'Heat Exhaustion': 'Overheated'})
        self.assertFalse([c['title'] for c in CARDS if 'Cold Chills' in c['effect_text'] or 'Heat Exhaustion' in c['effect_text']])

    def test_weather_shell_covers_rain_and_wind(self):
        shell = next(c for c in CARDS if c['title'] == 'Weather Shell')
        self.assertEqual(shell['effect_components'][0], {'type': 'weather_protection', 'weather': ['Rain', 'Wind']})


if __name__ == '__main__':
    unittest.main()
