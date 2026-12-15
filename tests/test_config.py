import os
import sys

# Ensure src is importable
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from clipdock.core.config import (
    atomic_write_json,
    export_config,
    get_icon_path,
    get_project_root,
    import_config,
    is_frozen,
    parse_ver,
)


def test_parse_ver():
    assert parse_ver("1.2.3") == (1, 2, 3)
    assert parse_ver("v2.0.10") == (2, 0, 10)
    assert parse_ver("") == (0,)
    assert parse_ver("invalid") == (0,)
    assert parse_ver("1.2.10") > parse_ver("1.2.9")


def test_is_frozen_default():
    assert is_frozen() is False


def test_get_project_root_exists():
    root = get_project_root()
    assert os.path.isdir(root)
    assert os.path.isfile(os.path.join(root, "requirements.txt"))


def test_get_icon_path():
    path = get_icon_path("icon.ico")
    assert path.endswith("icon.ico")


def test_export_and_import_config(tmp_path):
    cfg = tmp_path / "config.json"
    backup = tmp_path / "backup" / "config_bak.json"
    restored = tmp_path / "restored.json"

    cfg.write_text('{"theme": "dark", "quality": "1080p"}', encoding="utf-8")
    export_config(str(cfg), str(backup))
    assert backup.is_file()

    data = import_config(str(backup), str(restored))
    assert data["theme"] == "dark"
    assert restored.is_file()


def test_atomic_write_json(tmp_path):
    target = tmp_path / "nested" / "state.json"
    atomic_write_json(str(target), {"ok": True, "count": 3})
    assert target.is_file()
    atomic_write_json(str(target), {"ok": False, "count": 5})
    import json
    assert json.loads(target.read_text(encoding="utf-8")) == {"ok": False, "count": 5}
