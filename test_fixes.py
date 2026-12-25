"""Tests for the audit fixes: TLS default, download cap, Zerochan filename,
atomic/corruption-safe user prefs, chat allowlist."""
import json
import os

import bot
import shared
from workers.zerochan import safe_filename


def test_tls_verify_defaults_on():
    assert shared.tls_verify({}) is True
    assert shared.tls_verify({"verify_tls": True}) is True
    assert shared.tls_verify({"verify_tls": False}) is False  # explicit opt-out only
    assert bot.VERIFY_TLS is True  # env unset in tests


def test_download_cap():
    assert shared.exceeds_cap(shared.MAX_DOWNLOAD_BYTES + 1)
    assert not shared.exceeds_cap(shared.MAX_DOWNLOAD_BYTES)
    assert not shared.exceeds_cap(0)  # unknown size: stream check catches it


def test_zerochan_filename_cannot_escape():
    name = safe_filename(123, "https://x/%2e%2e%2f%2e%2e%2fevil.jpg")
    assert name == "123.jpg"
    assert safe_filename(7, "https://x/a.png?x=1") == "7.png"
    assert safe_filename(7, "https://x/noext") == "7.jpg"
    assert os.path.basename(name) == name


def test_chat_allowlist(monkeypatch):
    monkeypatch.setattr(bot, "ALLOWED_CHAT_IDS", set())
    assert bot.chat_allowed(-1001)  # empty = any group (old behaviour)
    monkeypatch.setattr(bot, "ALLOWED_CHAT_IDS", {"-1001"})
    assert bot.chat_allowed(-1001)
    assert not bot.chat_allowed(-2002)


def test_users_atomic_save_and_corrupt_recovery(tmp_path, monkeypatch):
    db = str(tmp_path / "bot_users.json")
    monkeypatch.setattr(bot, "DB_FILE", db)

    bot._save_users({"1": {"_prefs": {"as_doc": True}}})
    bot._save_users({"1": {"_prefs": {"as_doc": False}}, "2": {}})
    assert bot._load_users()["2"] == {}
    assert not os.path.exists(db + ".tmp")

    # Corrupt the main file: prefs come back from .bak, not wiped.
    with open(db, "w") as f:
        f.write("{not json")
    recovered = bot._load_users()
    assert recovered == {"1": {"_prefs": {"as_doc": True}}}

    # Corrupt both: file is moved aside, not silently overwritten.
    with open(db, "w") as f:
        f.write("{not json")
    os.remove(db + ".bak")
    assert bot._load_users() == {}
    assert os.path.exists(db + ".corrupt")
    assert not os.path.exists(db)


def test_known_chats_persist(tmp_path, monkeypatch):
    path = str(tmp_path / "known_chats.json")
    monkeypatch.setattr(bot, "KNOWN_CHATS_FILE", path)
    monkeypatch.setattr(bot, "_KNOWN_CHATS", set())
    monkeypatch.setattr(bot, "ALLOWED_CHAT_IDS", set())
    bot._remember_chat(-1001)
    bot._remember_chat(-1001)  # idempotent
    assert json.loads(open(path).read()) == ["-1001"]
    assert bot._load_known_chats() == {"-1001"}
