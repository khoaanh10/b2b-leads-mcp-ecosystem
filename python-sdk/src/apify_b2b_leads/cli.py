"""Rich-formatted zero-dependency CLI for ``apify-b2b-leads`` (``b2b-leads``)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from .catalog import (
    APIFY_STORE_PROFILE_URL,
    ActorSpec,
    estimate_actor_cost,
    get_actor,
    list_actors,
)
from .client import ApifyB2BLeadsError, B2BLeadsClient
from .exporters import export_csv, export_jsonl, records_to_csv_string, records_to_jsonl_string


def _truncate(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    return text[: max(1, width - 3)] + "..."


def _render_table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    header_line = "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"
    lines = [sep, header_line, sep]
    for row in rows:
        lines.append("| " + " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)) + " |")
    lines.append(sep)
    return "\n".join(lines)


def _load_records_file(path: Path) -> list[dict[str, Any]]:
    raw = path.read_text(encoding="utf-8-sig").strip()
    if not raw:
        return []
    if raw.startswith("[") or raw.startswith("{"):
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [item if isinstance(item, dict) else {"value": item} for item in parsed]
        if isinstance(parsed, dict):
            return [parsed]
    records: list[dict[str, Any]] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        records.append(item if isinstance(item, dict) else {"value": item})
    return records


def _cmd_list(args: argparse.Namespace) -> int:
    actors = list_actors(category=args.category, search=args.search)
    if args.json:
        payload = [
            {
                "slug": a.slug,
                "actor_id": a.actor_id,
                "method_name": a.method_name,
                "title": a.title,
                "category": a.category,
                "price_per_item_usd": a.price_per_item_usd,
                "store_url": a.store_url,
                "description": a.description,
            }
            for a in actors
        ]
        print(json.dumps(payload, indent=2))
        return 0

    if not actors:
        print("No Actors matched your filter.")
        return 0

    rows = [
        [
            str(idx),
            a.slug,
            a.category,
            f"${a.price_per_item_usd:.4f}",
            _truncate(a.description, 58),
        ]
        for idx, a in enumerate(actors, start=1)
    ]
    print(f"murmuring_booth Apify Store Catalog ({len(actors)} Actors) - {APIFY_STORE_PROFILE_URL}")
    print(_render_table(["#", "Actor Slug", "Category", "$/Item", "Description"], rows))
    return 0


def _cmd_info(args: argparse.Namespace) -> int:
    spec: ActorSpec = get_actor(args.actor)
    if args.json:
        print(
            json.dumps(
                {
                    **spec.model_dump(),
                    "actor_id": spec.actor_id,
                    "store_url": spec.store_url,
                    "run_sync_url": spec.run_sync_url,
                },
                indent=2,
            )
        )
        return 0

    print(f"Title:        {spec.title}")
    print(f"Actor ID:     {spec.actor_id}")
    print(f"Category:     {spec.category}")
    print(f"Pricing:      ${spec.price_per_item_usd:.4f} / item (Pay-Per-Event)")
    print(f"SDK Method:   client.{spec.method_name}(...)")
    print(f"Store URL:    {spec.store_url}")
    print(f"Sync API URL: {spec.run_sync_url}")
    print(f"Description:  {spec.description}")
    print("Default Input:")
    print(json.dumps(spec.default_input, indent=2))
    return 0


def _cmd_cost(args: argparse.Namespace) -> int:
    est = estimate_actor_cost(args.actor, args.items)
    if args.json:
        print(json.dumps(est.model_dump(), indent=2))
        return 0

    print(f"Actor:          {est.title} ({est.slug})")
    print(f"Items:          {est.items:,}")
    print(f"Price / Item:   ${est.price_per_item_usd:.4f}")
    print(f"Estimated Cost: ${est.estimated_cost_usd:.4f} USD")
    print(f"Apify Store:    {est.store_url}")
    return 0


def _parse_input_arg(args: argparse.Namespace) -> dict[str, Any]:
    if getattr(args, "input_file", None):
        raw = Path(args.input_file).read_text(encoding="utf-8-sig")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("--input-file must contain a JSON object.")
        return data
    if getattr(args, "input", None):
        data = json.loads(args.input)
        if not isinstance(data, dict):
            raise ValueError("--input must be a JSON object.")
        return data
    return {}


def _cmd_run(args: argparse.Namespace) -> int:
    actor_input = _parse_input_arg(args)
    with B2BLeadsClient(token=args.token) as client:
        items = client.run_actor(
            args.actor,
            actor_input,
            merge_defaults=not args.no_defaults,
            limit=args.limit,
        )

    if args.output:
        out_path = Path(args.output)
        fmt = args.format
        if fmt is None:
            suffix = out_path.suffix.lower()
            fmt = "csv" if suffix == ".csv" else "jsonl" if suffix == ".jsonl" else "json"
        if fmt == "csv":
            export_csv(items, out_path)
        elif fmt == "jsonl":
            export_jsonl(items, out_path)
        else:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved {len(items)} items to {out_path} ({fmt}).")
        return 0

    fmt = args.format or "json"
    if fmt == "csv":
        sys.stdout.write(records_to_csv_string(items))
    elif fmt == "jsonl":
        sys.stdout.write(records_to_jsonl_string(items))
    else:
        print(json.dumps(items, indent=2, ensure_ascii=False))
    return 0


def _cmd_export_csv(args: argparse.Namespace) -> int:
    if args.actor:
        actor_input = _parse_input_arg(args)
        with B2BLeadsClient(token=args.token) as client:
            items = client.run_actor(args.actor, actor_input, limit=args.limit)
    else:
        if not args.source:
            raise ValueError("Provide a source JSON/JSONL file path or use --actor <slug>.")
        items = _load_records_file(Path(args.source))

    out_path = export_csv(items, args.output)
    print(f"Exported {len(items)} flattened records to {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Create the top-level CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="b2b-leads",
        description=(
            "CLI for murmuring_booth's 216 Pay-Per-Event B2B Lead Generation & Intelligence Apify Actors "
            f"({APIFY_STORE_PROFILE_URL})."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List all 216 Apify Actors with pricing and descriptions.")
    p_list.add_argument("--category", help="Filter by category substring.")
    p_list.add_argument("--search", help="Search slug, title, or description.")
    p_list.add_argument("--json", action="store_true", help="Output catalog as JSON.")
    p_list.set_defaults(func=_cmd_list)

    p_info = sub.add_parser("info", help="Show detailed metadata, pricing & default input for an Actor.")
    p_info.add_argument("actor", help="Actor slug or SDK method name.")
    p_info.add_argument("--json", action="store_true", help="Output details as JSON.")
    p_info.set_defaults(func=_cmd_info)

    p_cost = sub.add_parser("cost", help="Estimate Pay-Per-Event USD cost for an Actor run.")
    p_cost.add_argument("actor", help="Actor slug or SDK method name.")
    p_cost.add_argument("--items", type=int, default=1000, help="Number of dataset items (default: 1000).")
    p_cost.add_argument("--json", action="store_true", help="Output estimate as JSON.")
    p_cost.set_defaults(func=_cmd_cost)

    p_run = sub.add_parser("run", help="Run an Apify Actor synchronously and output or save results.")
    p_run.add_argument("actor", help="Actor slug or SDK method name.")
    p_run.add_argument("--input", help="JSON object string passed as Actor input.")
    p_run.add_argument("--input-file", help="Path to a JSON file passed as Actor input.")
    p_run.add_argument("--token", help="Apify API token (defaults to APIFY_TOKEN env var).")
    p_run.add_argument("--limit", type=int, help="Maximum dataset items to return.")
    p_run.add_argument("--no-defaults", action="store_true", help="Do not merge Actor default_input.")
    p_run.add_argument("--output", "-o", help="Output file path (.json, .jsonl, or .csv).")
    p_run.add_argument("--format", choices=["json", "jsonl", "csv"], help="Output format.")
    p_run.set_defaults(func=_cmd_run)

    p_csv = sub.add_parser("export-csv", help="Flatten JSON/JSONL records (or live Actor run) to Excel/CRM CSV.")
    p_csv.add_argument("source", nargs="?", help="Input JSON or JSONL file path (omit when using --actor).")
    p_csv.add_argument("--output", "-o", required=True, help="Destination CSV file path.")
    p_csv.add_argument("--actor", help="Optional: run this Actor live instead of reading a local file.")
    p_csv.add_argument("--input", help="JSON object string when using --actor.")
    p_csv.add_argument("--input-file", help="JSON input file path when using --actor.")
    p_csv.add_argument("--token", help="Apify API token when using --actor.")
    p_csv.add_argument("--limit", type=int, help="Max items when using --actor.")
    p_csv.set_defaults(func=_cmd_export_csv)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point returning POSIX exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (KeyError, ValueError, ApifyB2BLeadsError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
