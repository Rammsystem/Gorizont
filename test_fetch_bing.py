import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fetch_bing


class CollectorTests(unittest.TestCase):
    def test_partial_market_result(self):
        image = {"urlbase": "/th?id=OHR.Example", "startdate": "20261229"}
        with patch.object(fetch_bing, "fetch_json_with_retry",
                          side_effect=[{"images": [image]}, TimeoutError()]):
            market, images = fetch_bing.fetch_market("en-US")
        self.assertEqual(market, "en-US")
        self.assertEqual(images, [image])

    def test_normalize_url_preserves_query(self):
        self.assertEqual(
            fetch_bing.normalize_url("https://www.bing.com/th?id=OHR.Example&x=1"),
            "https://www.bing.com/th/id/OHR.Example?x=1",
        )

    def test_failed_write_removes_temporary_file(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "data.json"
            target.write_text('{"old": true}', encoding="utf-8")
            with patch.object(fetch_bing, "DATA_FILE", target), \
                 patch.object(json, "dump", side_effect=OSError("test failure")):
                with self.assertRaises(SystemExit):
                    fetch_bing.write_database({})
            self.assertEqual(target.read_text(encoding="utf-8"), '{"old": true}')
            self.assertEqual(list(Path(directory).iterdir()), [target])


if __name__ == "__main__":
    unittest.main()
