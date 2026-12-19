from pathlib import Path

import onepiece
import onepiece.cli
import onepiece.store
import wabi_ledger
import wabi_ledger.cli
import wabi_ledger.store
from wabi_ledger.cli import parser


def test_legacy_imports_share_canonical_classes():
    assert onepiece.__version__ == wabi_ledger.__version__
    assert onepiece.cli is wabi_ledger.cli
    assert onepiece.store is wabi_ledger.store
    assert onepiece.Store is wabi_ledger.Store


def test_cli_keeps_existing_default_store_and_cache(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    args = ["datasets", "fetch", "catalog.json", "--id", "run", "--destination", "output"]
    assert parser().parse_args(["check"]).store == Path(".wabi_ledger")
    assert parser().parse_args(args).cache == tmp_path / ".cache/wabi_ledger/datasets"

    Path(".onepiece").mkdir()
    legacy_cache = tmp_path / ".cache/onepiece/datasets"
    legacy_cache.mkdir(parents=True)
    assert parser().parse_args(["check"]).store == Path(".onepiece")
    assert parser().parse_args(args).cache == legacy_cache

    Path(".wabi_ledger").mkdir()
    assert parser().parse_args(["check"]).store == Path(".wabi_ledger")
    assert parser().parse_args(["--store", "explicit", "check"]).store == "explicit"
