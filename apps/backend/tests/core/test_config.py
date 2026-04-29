"""Tests for config singleton — no external deps."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from src.core.config import Config, _default_config_dict, _merge_dicts, get_config, reset_config


class TestMergeDicts:
    def test_merge_shallow(self) -> None:
        base = {"a": 1, "b": 2}
        override = {"b": 3}
        result = _merge_dicts(base, override)
        assert result == {"a": 1, "b": 3}

    def test_merge_nested(self) -> None:
        base = {"app": {"name": "x", "version": "1"}}
        override = {"app": {"version": "2"}}
        result = _merge_dicts(base, override)
        assert result == {"app": {"name": "x", "version": "2"}}


class TestConfigDefaults:
    def test_default_values(self) -> None:
        cfg = Config(raw={})
        assert cfg.app_name == "ultralytics-benchmark"
        assert cfg.backend_port == 8000
        assert cfg.api_prefix == "/api/v1"
        assert cfg.mcp_prefix == "/mcp"
        assert cfg.queue_provider == "in_memory"
        assert cfg.max_workers == 2
        assert cfg.default_confidence_threshold == 0.25
        assert cfg.default_iou_threshold == 0.45
        assert cfg.max_batch_size == 16

    def test_user_override(self) -> None:
        raw = {"backend": {"port": 9999}}
        cfg = Config(raw=raw)
        assert cfg.backend_port == 9999
        assert cfg.backend_host == "0.0.0.0"  # fallback


class TestConfigLoad:
    def test_creates_missing_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            assert not path.exists()
            cfg = Config.load(path)
            assert path.exists()
            assert cfg.app_name == "ultralytics-benchmark"

    def test_reads_existing_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"backend": {"port": 7777}}))
            cfg = Config.load(path)
            assert cfg.backend_port == 7777

    def test_singleton_reset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"app": {"name": "test"}}))
            reset_config(path)
            cfg = get_config()
            assert cfg.app_name == "test"
