"""Compatibility imports for the original Wabi Record package name."""

import importlib
import sys

from wabi_record import *
from wabi_record import __all__, __version__

# Share module identities for callers that mix the two package names.
for module in (
    "_explorer_claims", "_explorer_projection", "cube_scoring", "datasets",
    "explorer", "explorer_server", "model", "report", "scoring", "store", "sysml",
):
    target = importlib.import_module(f"wabi_record.{module}")
    sys.modules[f"{__name__}.{module}"] = target
    globals()[module] = target
