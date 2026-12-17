"""Command-line interface for unitree-un383-calc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional, Tuple

from .calculator import PACKAGING_MODES, calculate_shipment, generate_packing_list_markdown
from .models import BATTERY_PROFILES


def _parse_dims(raw: Optional[str]) -> Optional[Tuple[int, int, int]]:
    if not raw:
        return None
    parts = [int(p.strip()) for p in raw.lower().replace("x", ",").split(",") if p.strip()]
    if len(parts) != 3:
        raise ValueError(f"Expected LxWxH in cm (e.g. 132x62x52), got '{raw}'.")
    return (parts[0], parts[1], parts[2])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-un383-calc",
        description="Unitree lithium battery UN38.3 30% SOC airfreight gate and crate weight calculator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    profiles = sorted(BATTERY_PROFILES.keys())

    for cmd_name, help_msg in (
        ("calc", "Evaluate battery UN38.3 classification, SOC, and crate chargeable weight."),
        ("packlist", "Generate a forwarder-ready Markdown packing list & document checklist."),
        ("demo", "Run a reference airfreight calculation using default profile crate specs."),
    ):
        p = sub.add_parser(cmd_name, help=help_msg)
        p.add_argument("--profile", choices=profiles, default="g1-edu")
        p.add_argument("--units", type=int, default=1)
        p.add_argument("--batteries", type=int, default=None)
        p.add_argument("--mode", choices=list(PACKAGING_MODES), default="with_equipment")
        p.add_argument("--soc", type=float, default=28.0, help="State of charge percentage (0-100).")
        p.add_argument("--crate-cm", help="Crate dimensions in cm as LxWxH (e.g. 132x62x52).")
        p.add_argument("--tare-kg", type=float, default=None)
        p.add_argument("--strict", action="store_true", help="Exit code 2 on WARN status.")
        p.add_argument("--format", choices=["text", "json", "markdown"], default="markdown" if cmd_name == "packlist" else "text")
        p.add_argument("--out", help="Write report output to a file path.")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    dims = _parse_dims(args.crate_cm)
    res = calculate_shipment(
        args.profile,
        unit_count=args.units,
        battery_count=args.batteries,
        packaging_mode=args.mode,
        soc_pct=args.soc,
        crate_cm=dims,
        crate_tare_kg=args.tare_kg,
    )

    if args.format == "json":
        rendered = json.dumps(res.to_dict(), indent=2)
    elif args.format == "markdown":
        rendered = generate_packing_list_markdown(res)
    else:
        rendered = res.to_text()

    if args.out:
        Path(args.out).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)

    if res.status == "REJECT":
        return 1
    if res.status == "WARN" and args.strict:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
