"""Compatibility entry point for `python -m onepiece.cli`."""

import sys

from wabi_record import cli

if __name__ == "__main__":
    raise SystemExit(cli.main())

sys.modules[__name__] = cli
