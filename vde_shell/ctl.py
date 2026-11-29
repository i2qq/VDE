#!/usr/bin/env python3
"""
Instant IPC controller for the VDE Unified Shell Daemon.
Usage:
    vde-shell-ctl toggle-start
    vde-shell-ctl toggle-quicksettings
    vde-shell-ctl reload-mica
    vde-shell-ctl quit
"""

import os
import socket
import sys

SOCKET_PATH = os.path.expanduser("~/.cache/vde/shell.sock")


def send_command(cmd):
    if not os.path.exists(SOCKET_PATH):
        return False
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(0.6)
    try:
        sock.connect(SOCKET_PATH)
        sock.sendall(cmd.encode("utf-8"))
        return True
    except OSError:
        return False
    finally:
        sock.close()


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "toggle-start"
    if not send_command(cmd):
        sys.exit(1)


if __name__ == "__main__":
    main()
