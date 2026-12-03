#!/usr/bin/env python3
"""Emit a DSH --patch overlay from this trusted checkout."""

import argparse
import json
from pathlib import Path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--with-swarm-board",
        action="store_true",
        help="register /portable-swarm while another plugin owns /swarm",
    )
    args = parser.parse_args()
    entry = {
        "id": "portable-swarm",
        "name": (Path(__file__).resolve().parent / "index.mjs").as_uri(),
    }
    if args.with_swarm_board:
        entry["config"] = {"commandName": "portable-swarm"}
    print(json.dumps([{"insert": [entry]}], ensure_ascii=False, indent=2))
