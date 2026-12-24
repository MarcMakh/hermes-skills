#!/usr/bin/env python3
"""Launch or check the JARVIS command center.

Pure standard library. Pings JARVIS's health endpoint; if it's down, starts the
server (hidden, no browser) and waits for it to come up. Prints ONLY the dashboard
URL to stdout; status/warnings go to stderr.

Usage:
    python launch.py            # start if needed, print URL
    python launch.py --check    # report status only, never start (exit 2 if down)

Env overrides:
    JARVIS_HOME   path to the JARVIS checkout (default ~/Documents/PythonProjects/JARVIS)
    JARVIS_PORT   port (default 7717)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HOME = Path(os.environ.get("JARVIS_HOME", Path.home() / "Documents" / "PythonProjects" / "JARVIS"))
PORT = int(os.environ.get("JARVIS_PORT", "7717"))
URL = f"http://127.0.0.1:{PORT}"


def health() -> dict | None:
    try:
        with urllib.request.urlopen(URL + "/api/health", timeout=2) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def main(argv: list[str]) -> int:
    check_only = "--check" in argv

    h = health()
    if h:
        print(URL)
        print(f"JARVIS already online (v{h.get('version')})", file=sys.stderr)
        return 0

    if check_only:
        print("JARVIS is not running.", file=sys.stderr)
        return 2

    if not HOME.exists():
        print(f"JARVIS_HOME not found: {HOME}", file=sys.stderr)
        return 3

    flags = 0
    if sys.platform == "win32":
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)

    print(f"Starting JARVIS from {HOME} ...", file=sys.stderr)
    subprocess.Popen(
        ["uv", "run", "jarvis", "--no-browser"],
        cwd=str(HOME),
        creationflags=flags,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for _ in range(40):
        time.sleep(1)
        if health():
            print(URL)
            print("JARVIS started.", file=sys.stderr)
            return 0

    print("JARVIS failed to start within the timeout.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
