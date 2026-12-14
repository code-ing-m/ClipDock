import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from clipdock.core.updater import (
    UpdateBlockedError,
    apply_update_with_rollback,
    compute_sha256,
    verify_sha256,
)


def test_sha256_verify(tmp_path):
    f = tmp_path / "app.zip"
    f.write_bytes(b"clipdock-release-binary")
    digest = compute_sha256(str(f))
    assert verify_sha256(str(f), digest) is True
    assert verify_sha256(str(f), digest.upper()) is True
    assert verify_sha256(str(f), "0" * 64) is False


def test_update_blocked_while_downloading(tmp_path):
    target = tmp_path / "ClipDock.exe"
    new_file = tmp_path / "ClipDock_new.exe"
    target.write_bytes(b"old")
    new_file.write_bytes(b"new")

    with pytest.raises(UpdateBlockedError):
        apply_update_with_rollback(str(target), str(new_file), is_downloading=True)
    assert target.read_bytes() == b"old"


def test_update_blocked_on_bad_hash(tmp_path):
    target = tmp_path / "ClipDock.exe"
    new_file = tmp_path / "ClipDock_new.exe"
    target.write_bytes(b"old")
    new_file.write_bytes(b"new")

    with pytest.raises(UpdateBlockedError):
        apply_update_with_rollback(str(target), str(new_file), expected_sha256="deadbeef")
    assert target.read_bytes() == b"old"


def test_update_success_and_cleanup(tmp_path):
    target = tmp_path / "ClipDock.exe"
    new_file = tmp_path / "ClipDock_new.exe"
    target.write_bytes(b"old")
    new_file.write_bytes(b"new")
    digest = compute_sha256(str(new_file))

    apply_update_with_rollback(str(target), str(new_file), expected_sha256=digest)
    assert target.read_bytes() == b"new"
    assert not (tmp_path / "ClipDock.exe.bak").exists()
