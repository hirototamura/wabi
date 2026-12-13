"""Compatibility imports for the original Wabi Record package name."""

import importlib
import sys

import wabi_record

# Share module identities for exceptions, classes, and packaged resources.
for module in (
    "_explorer_claims", "_explorer_projection", "cli", "cube_scoring", "datasets",
    "explorer", "explorer_server", "model", "report", "scoring", "store", "sysml",
):
    sys.modules[f"{__name__}.{module}"] = importlib.import_module(f"wabi_record.{module}")

sys.modules[__name__] = wabi_record
