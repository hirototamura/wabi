import sys
import os
from pathlib import Path

if os.environ.get("WABI_LEDGER_TEST_INSTALLED") != "1":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
