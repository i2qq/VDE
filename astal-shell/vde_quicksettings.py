#!/usr/bin/env python3
"""
Legacy entrypoint shim — delegates cleanly to the unified VDE v2 Shell Daemon
so the old cartoon-emoji Quick Settings window is never shown.
"""

import os
import sys

for _cand in (os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "/usr/share/vde"):
    if os.path.isdir(os.path.join(_cand, "vde_shell")) and _cand not in sys.path:
        sys.path.insert(0, _cand)

from vde_shell.ctl import send_command  # noqa: E402


def main():
    if not send_command("toggle-quicksettings"):
        sys.exit(1)


if __name__ == "__main__":
    main()
