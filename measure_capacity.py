#!/usr/bin/env python3
"""Measure a Muse home's capacity and append one row to the ledger.

Dry run:  measure_capacity.py --dry-run
Real run: reads config.json beside this file (endpoint_url + token),
POSTs one aggregate measurement row to the Apps Script endpoint.
No filenames are collected, only aggregate byte counts.
"""
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HOME = Path("/home/YOUR_MUSE_HOME")
BASE = Path(__file__).resolve().parent
CONFIG = BASE / "config.json"
LOG = BASE / "measure.log"

CLUSTERS = {
    "home_bytes": HOME,
    "workspace_bytes": HOME / "workspace",
    "user_uploads_bytes": HOME / "workspace" / "user",
    "your_files_bytes": HOME / "workspace" / "your_files",
    "browser_snapshots_bytes": HOME / "workspace" / ".hatch-browser",
    "agents_bytes": HOME / "agents",
    "memory_bytes": HOME / "memory",
}


def dir_bytes(path: Path) -> int:
    total = 0
    for root, dirs, files in os.walk(path, followlinks=False):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def measure() -> dict:
    out = subprocess.check_output(
        ["df", "-B1", "--output=size,used,avail", str(HOME)], text=True
    ).strip().splitlines()[-1].split()
    total, used, free = (int(x) for x in out)
    row = {
        "measured_at_local": datetime.now(ZoneInfo("YOUR_TIMEZONE")).strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "total_bytes": total,
        "used_bytes": used,
        "free_bytes": free,
        "used_percent": used / total if total else 0,
    }
    for key, path in CLUSTERS.items():
        row[key] = dir_bytes(path) if path.exists() else 0
    return row


def main() -> int:
    row = measure()
    if "--dry-run" in sys.argv:
        print(json.dumps(row, ensure_ascii=False, indent=2))
        return 0

    # Sanity guard: never write a row measured in the wrong namespace
    # (e.g. a service whose HOME/df view is the guest rootfs, not the
    # 150 GiB home volume). A refused row is better than a corrupt one.
    if row["total_bytes"] < 100 * 1024**3 or row["workspace_bytes"] == 0:
        msg = (
            f"{row['measured_at_local']} ERROR implausible measurement "
            f"total={row['total_bytes']} workspace={row['workspace_bytes']}; not sent\n"
        )
        with LOG.open("a") as fh:
            fh.write(msg)
        print(msg, file=sys.stderr)
        return 3

    config = json.loads(CONFIG.read_text())
    endpoint = (config.get("endpoint_url") or "").strip()
    token = (config.get("token") or "").strip()
    if not endpoint or not token:
        print("config.json missing endpoint_url or token", file=sys.stderr)
        return 2

    payload = json.dumps({"token": token, "row": row}).encode()
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8", "replace")
    except Exception as exc:  # log and fail visibly to the timer
        with LOG.open("a") as fh:
            fh.write(f"{row['measured_at_local']} ERROR {exc}\n")
        print(f"POST failed: {exc}", file=sys.stderr)
        return 1

    with LOG.open("a") as fh:
        fh.write(f"{row['measured_at_local']} OK {body[:200]}\n")
    print(body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
