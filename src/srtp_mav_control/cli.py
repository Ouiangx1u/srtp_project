"""Command-line entry points for local MAVLink experiments."""

from __future__ import annotations

import argparse
import sys

from .config import ConnectionConfig
from .mavlink_client import MavlinkClient, MavlinkConnectionError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SRTP MAVLink control tools")
    parser.add_argument("--device", default=ConnectionConfig.device)
    parser.add_argument("--baud", type=int, default=ConnectionConfig.baud)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    client = MavlinkClient(ConnectionConfig(device=args.device, baud=args.baud))
    try:
        master = client.connect()
    except MavlinkConnectionError as exc:
        print(f"Connection failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    print(f"Connected to system {master.target_system}, component {master.target_component}")


if __name__ == "__main__":
    main()
