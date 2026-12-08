#!/usr/bin/env python3
"""Convert a directory of PDFs and maintain a compact JSONL index."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from convert_pdf import ConversionResult, convert_pdf


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a PDF directory into a deduplicated Markdown collection."
    )
    parser.add_argument("input_dir", type=Path, help="Directory containing PDFs")
    parser.add_argument("output_dir", type=Path, help="Dedicated Markdown directory")
    parser.add_argument(
        "--recursive", action="store_true", help="Include PDFs in subdirectories"
    )
    parser.add_argument(
        "--force-changed",
        action="store_true",
        help="Replace outputs whose source SHA-256 changed",
    )
    parser.add_argument(
        "--no-frontmatter",
        action="store_true",
        help="Write raw MarkItDown output; disables hash-based skipping",
    )
    return parser.parse_args()


def format_bytes(value: int) -> str:
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{value} B"


def main() -> int:
    args = parse_args()
    source_root = args.input_dir.expanduser().resolve()
    output_root = args.output_dir.expanduser().resolve()
    if not source_root.is_dir():
        print(f"error: input directory not found: {source_root}", file=sys.stderr)
        return 2

    iterator = source_root.rglob("*.pdf") if args.recursive else source_root.glob("*.pdf")
    sources = sorted(path for path in iterator if path.is_file())
    if not sources:
        print(f"error: no PDF files found in {source_root}", file=sys.stderr)
        return 2

    manifest = output_root / "index.jsonl"
    results: list[ConversionResult] = []
    failures: list[tuple[Path, str]] = []
    for source in sources:
        relative_output = source.relative_to(source_root).with_suffix(".md")
        destination = output_root / relative_output
        try:
            result = convert_pdf(
                source,
                destination,
                force=args.force_changed,
                skip_unchanged=not args.no_frontmatter,
                no_frontmatter=args.no_frontmatter,
                manifest=manifest,
            )
            results.append(result)
            print(f"{result.status.upper()}\t{relative_output}")
        except Exception as exc:
            failures.append((source, str(exc)))
            print(f"FAILED\t{source}\t{exc}", file=sys.stderr)

    converted = sum(result.status == "converted" for result in results)
    skipped = sum(result.status == "skipped" for result in results)
    source_bytes = sum(path.stat().st_size for path in sources)
    markdown_bytes = sum(result.markdown_bytes for result in results)
    print("\nSummary")
    print(f"PDF files: {len(sources)}")
    print(f"Converted: {converted}")
    print(f"Skipped unchanged: {skipped}")
    print(f"Failed: {len(failures)}")
    print(f"Source size: {format_bytes(source_bytes)} ({source_bytes} bytes)")
    print(f"Markdown size: {format_bytes(markdown_bytes)} ({markdown_bytes} bytes)")
    print(f"Index: {manifest}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
