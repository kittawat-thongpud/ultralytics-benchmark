"""Verify config.json auto-create and merge behavior in integration context."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.core.config import Config, get_config, reset_config


class TestConfigMirror(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp()
        reset_config()

    def test_creates_default_config_when_missing(self) -> None:
        path = Path(self.tmp) / "config.json"
        self.assertFalse(path.exists())
        cfg = Config.load(path)
        self.assertTrue(path.exists())
        self.assertEqual(cfg.app_name, "ultralytics-benchmark")
        self.assertEqual(cfg.backend_port, 8000)

    def test_merges_user_values_with_defaults(self) -> None:
        path = Path(self.tmp) / "config.json"
        path.write_text(json.dumps({"backend": {"port": 9000}}))
        cfg = Config.load(path)
        self.assertEqual(cfg.backend_port, 9000)
        self.assertEqual(cfg.backend_host, "0.0.0.0")
        self.assertEqual(cfg.api_prefix, "/api/v1")

    def test_singleton_returns_same_instance(self) -> None:
        path = Path(self.tmp) / "config.json"
        cfg1 = Config.load(path)
        cfg2 = Config.load(path)
        self.assertEqual(cfg1, cfg2)


if __name__ == "__main__":
    unittest.main()
