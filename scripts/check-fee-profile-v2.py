#!/usr/bin/env python3
"""Draft AIP-32 arithmetic reference only; no provider or payment calls."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/aifp1-fee-v2-draft.json").read_text())

def split(gross, bps):
    if type(gross) is not int or gross <= 0:
        raise ValueError("positive integer gross required")
    if type(bps) is not int or not 100 <= bps <= 500:
        raise ValueError("rate outside authorized profile bounds")
    fee = gross * bps // 10000
    if fee == 0:
        raise ValueError("fee rounds to zero")
    return gross - fee, fee

class FeeProfileTests(unittest.TestCase):
    def test_schema_bounds(self):
        self.assertEqual(SCHEMA["properties"]["treasury_bps"], {
            "type": "integer", "minimum": 100, "maximum": 500
        })
        self.assertEqual(SCHEMA["properties"]["creator_bps"], {"const": 0})
        self.assertEqual(SCHEMA["properties"]["route_class"], {"const": "AIFP-1"})
    def test_reference_tiers(self):
        for gross, low, high in [(500, 5, 25), (2000, 20, 100), (5000, 50, 250)]:
            self.assertEqual(split(gross, 100), (gross-low, low))
            self.assertEqual(split(gross, 500), (gross-high, high))
    def test_all_rates_and_conservation(self):
        for bps in range(100, 501):
            for gross in (500, 2000, 5000, 10003, 10**24):
                merchant, fee = split(gross, bps)
                self.assertEqual(merchant + fee, gross)
                self.assertEqual(fee, gross * bps // 10000)
    def test_out_of_range(self):
        for bps in (0, 99, 501, 10000, 100.5, True, "500"):
            with self.assertRaises(ValueError):
                split(500, bps)
    def test_rounding(self):
        self.assertEqual(split(101, 250), (99, 2))
        for gross in (0, -1, 1, 99, True, 100.5):
            with self.assertRaises(ValueError):
                split(gross, 100)
    def test_fee_snapshot(self):
        original = split(10000, 100)
        self.assertEqual(original, (9900, 100))
        self.assertEqual(split(10000, 500), (9500, 500))
        self.assertEqual(original, (9900, 100))

if __name__ == "__main__":
    unittest.main()
