import os
import sys

# Ensure src is importable
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from clipdock.core.config import get_icon_path, get_project_root, is_frozen, parse_ver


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
