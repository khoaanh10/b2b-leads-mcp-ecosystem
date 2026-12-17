"""Excel/CRM-friendly CSV and JSONL exporters with recursive flattening."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Mapping, Sequence


def _serialize_scalar(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def flatten_record(
    record: Mapping[str, Any],
    *,
    separator: str = ".",
    list_separator: str = "; ",
    prefix: str = "",
) -> dict[str, Any]:
    """Flatten nested dicts and lists into a single-level CRM/Excel-safe dictionary.

    - Nested dicts become dot-separated keys (e.g. ``company.hq.city``).
    - Lists of scalars are joined with ``list_separator`` (e.g. ``"a@x.com; b@x.com"``).
    - Lists containing dicts or nested lists are serialized as compact JSON strings so no data is lost.
    """
    flat: dict[str, Any] = {}
    for key, value in record.items():
        full_key = f"{prefix}{separator}{key}" if prefix else str(key)
        if isinstance(value, Mapping):
            if not value:
                flat[full_key] = ""
            else:
                flat.update(
                    flatten_record(
                        value,
                        separator=separator,
                        list_separator=list_separator,
                        prefix=full_key,
                    )
                )
        elif isinstance(value, list):
            if not value:
                flat[full_key] = ""
            elif all(not isinstance(item, (Mapping, list)) for item in value):
                flat[full_key] = list_separator.join(
                    _serialize_scalar(item) for item in value if item is not None
                )
            else:
                flat[full_key] = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        else:
            flat[full_key] = "" if value is None else value
    return flat


def records_to_csv_string(
    items: Sequence[Mapping[str, Any]],
    *,
    separator: str = ".",
    list_separator: str = "; ",
) -> str:
    """Serialize a sequence of records into a flattened CSV string."""
    if not items:
        return ""

    flattened = [
        flatten_record(item, separator=separator, list_separator=list_separator)
        for item in items
    ]
    fieldnames: list[str] = []
    seen: set[str] = set()
    for row in flattened:
        for key in row.keys():
            if key not in seen:
                seen.add(key)
                fieldnames.append(key)

    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer,
        fieldnames=fieldnames,
        extrasaction="ignore",
        restval="",
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerows(flattened)
    return buffer.getvalue()


def export_csv(
    items: Sequence[Mapping[str, Any]],
    path: str | Path,
    *,
    separator: str = ".",
    list_separator: str = "; ",
    encoding: str = "utf-8-sig",
) -> Path:
    """Export records to an Excel/CRM-ready CSV file (UTF-8 with BOM by default)."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    csv_content = records_to_csv_string(
        items,
        separator=separator,
        list_separator=list_separator,
    )
    output_path.write_text(csv_content, encoding=encoding, newline="")
    return output_path


def records_to_jsonl_string(
    items: Sequence[Mapping[str, Any]],
    *,
    flatten: bool = False,
    separator: str = ".",
    list_separator: str = "; ",
) -> str:
    """Serialize a sequence of records into a newline-delimited JSONL string."""
    lines: list[str] = []
    for item in items:
        payload = (
            flatten_record(item, separator=separator, list_separator=list_separator)
            if flatten
            else dict(item)
        )
        lines.append(json.dumps(payload, ensure_ascii=False))
    return ("\n".join(lines) + "\n") if lines else ""


def export_jsonl(
    items: Sequence[Mapping[str, Any]],
    path: str | Path,
    *,
    flatten: bool = False,
    separator: str = ".",
    list_separator: str = "; ",
    encoding: str = "utf-8",
) -> Path:
    """Export records to a newline-delimited JSONL file."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    content = records_to_jsonl_string(
        items,
        flatten=flatten,
        separator=separator,
        list_separator=list_separator,
    )
    output_path.write_text(content, encoding=encoding)
    return output_path
