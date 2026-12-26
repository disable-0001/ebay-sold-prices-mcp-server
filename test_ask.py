import json
import pathlib
import tomllib
import unittest

import ask


class Test(unittest.TestCase):
    def test_arguments(self):
        self.assertEqual(ask.arguments(["dyson v11", "site=co.uk", "min_price=80", "days=30"]),
                         {"q": "dyson v11", "site": "co.uk", "min_price": 80.0, "days": 30})
        self.assertIs(ask.arguments(["x y", "raw=true"])["raw"], True)
        for wrong in ([], ["a", "barcode=194502876062"]):
            with self.assertRaises(SystemExit):
                ask.arguments(wrong)

    def test_table_without_a_rate(self):
        text = ask.table({"summary": dict(median=1, average=1, currency="EUR", sales_used=1, units_sold=1,
                                          listings_sold=1, listings_unsold=0, sell_through=None)})
        self.assertIn("sell-through -", text)

    def test_client_files(self):
        for path in pathlib.Path("clients").glob("*.json"):
            self.assertIn("https://barcodes.gg/mcp", json.dumps(json.loads(path.read_text())))
        self.assertEqual(tomllib.loads(pathlib.Path("clients/codex.config.toml").read_text())
                         ["mcp_servers"]["ebay-sold-prices"]["url"], "https://barcodes.gg/mcp")


if __name__ == "__main__":
    unittest.main()
