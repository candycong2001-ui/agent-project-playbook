#!/usr/bin/env python3
"""Check local paths in a selected Codex config without starting any servers."""

from __future__ import annotations

import argparse
from pathlib import Path


def check_paths(config: dict) -> list[str]:
    findings = []
    for name, server in config.get("mcp_servers", {}).items():
        if not server.get("enabled", True):
            continue
        for key in ("command", "cwd"):
            value = server.get(key)
            if not isinstance(value, str) or not Path(value).is_absolute():
                continue
            path = Path(value)
            if not (path.is_dir() if key == "cwd" else path.is_file()):
                findings.append(f"mcp_servers.{name}: missing {key}")
    for name, market in config.get("marketplaces", {}).items():
        if market.get("source_type") != "local":
            continue
        source = market.get("source")
        if isinstance(source, str) and Path(source).is_absolute() and not Path(source).is_dir():
            findings.append(f"marketplaces.{name}: missing local source")
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    try:
        import tomllib
    except ImportError:
        parser.error("use Python 3.11 or later for this optional check")
    try:
        with args.config.open("rb") as stream:
            findings = check_paths(tomllib.load(stream))
    except (OSError, ValueError, TypeError, AttributeError):
        parser.error("cannot read the selected TOML configuration")
    print("Local absolute paths only. Server availability and authentication were not tested.")
    for finding in findings:
        print(finding)
    print(f"Missing paths: {len(findings)}")
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())
