#!/usr/bin/env python3
"""Convert one local PDF to UTF-8 Markdown with Microsoft MarkItDown."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import sys
import tempfile

from shared_runtime import PACKAGES, activate

activate()


@dataclass(frozen=True)
class ConversionResult:
    status: str
    source_path: str
    output_path: str
    source_sha256: str
    source_bytes: int
    markdown_bytes: int
    converter: str
    converter_version: str
    updated_at: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a local PDF to model-friendly Markdown."
    )
    parser.add_argument("input_pdf", type=Path, help="Path to the source PDF")
    parser.add_argument("output_md", type=Path, help="Path for the Markdown output")
    parser.add_argument(
        "--force", action="store_true", help="Replace a changed output file"
    )
    parser.add_argument(
        "--skip-unchanged",
        action="store_true",
        help="Reuse output when its recorded source SHA-256 still matches",
    )
    parser.add_argument(
        "--manifest", type=Path, help="Update this JSONL document index"
    )
    parser.add_argument(
        "--no-frontmatter",
        action="store_true",
        help="Write only the Markdown returned by MarkItDown",
    )
    return parser.parse_args()


def yaml_string(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def recorded_source_hash(path: Path) -> str | None:
    try:
        with path.open("r", encoding="utf-8") as stream:
            if stream.readline().rstrip("\r\n") != "---":
                return None
            for _ in range(40):
                line = stream.readline()
                if not line or line.rstrip("\r\n") == "---":
                    break
                key, separator, value = line.partition(":")
                if separator and key.strip() == "source_sha256":
                    return value.strip().strip('"\'')
    except (OSError, UnicodeError):
        return None
    return None


def markitdown_version() -> str:
    try:
        return version("markitdown")
    except PackageNotFoundError:
        return "unknown"


def extract_markdown(source: Path) -> str:
    try:
        from markitdown import MarkItDown
    except ImportError as exc:
        raise RuntimeError(
            f"MarkItDown could not be imported with {sys.executable}. "
            f"Shared packages: {PACKAGES}. "
            f"Original error: {type(exc).__name__}: {exc}. "
            "Run scripts/shared_runtime.py to diagnose missing packages or access errors; "
            "do not reinstall into a task directory."
        ) from exc

    converter = MarkItDown(enable_plugins=False)
    if hasattr(converter, "convert_local"):
        result = converter.convert_local(str(source))
    else:
        # Compatibility with older releases. The path has already been validated
        # as a local PDF, so this fallback does not accept user-provided URLs.
        result = converter.convert(str(source))

    markdown = getattr(result, "markdown", None)
    if markdown is None:
        markdown = getattr(result, "text_content", None)
    if not isinstance(markdown, str) or not markdown.strip():
        raise RuntimeError(
            "MarkItDown returned no text. The PDF may be scanned, image-only, encrypted, or damaged."
        )
    return markdown.strip() + "\n"


def write_atomic(destination: Path, content: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        os.replace(temporary_name, destination)
    except BaseException:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def update_manifest(manifest: Path, result: ConversionResult) -> None:
    manifest = manifest.expanduser().resolve()
    records: dict[str, dict[str, object]] = {}
    if manifest.exists():
        with manifest.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        f"Invalid JSONL manifest at line {line_number}: {manifest}"
                    ) from exc
                output_path = record.get("output_path")
                if isinstance(output_path, str):
                    records[output_path] = record
    record = asdict(result)
    records[result.output_path] = record
    content = "".join(
        json.dumps(records[key], ensure_ascii=False, sort_keys=True) + "\n"
        for key in sorted(records)
    )
    write_atomic(manifest, content)


def validate_paths(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise ValueError(f"input file not found: {source}")
    if source.suffix.lower() != ".pdf":
        raise ValueError("input must use the .pdf extension")
    with source.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError("input does not have a valid PDF signature")
    if destination.suffix.lower() != ".md":
        raise ValueError("output must use the .md extension")


def convert_pdf(
    input_pdf: Path,
    output_md: Path,
    *,
    force: bool = False,
    skip_unchanged: bool = False,
    no_frontmatter: bool = False,
    manifest: Path | None = None,
) -> ConversionResult:
    source = input_pdf.expanduser().resolve()
    destination = output_md.expanduser().resolve()
    validate_paths(source, destination)

    source_hash = sha256_file(source)
    source_size = source.stat().st_size
    converter_version = markitdown_version()

    if destination.exists():
        unchanged = (
            skip_unchanged
            and not no_frontmatter
            and recorded_source_hash(destination) == source_hash
        )
        if unchanged:
            result = ConversionResult(
                status="skipped",
                source_path=str(source),
                output_path=str(destination),
                source_sha256=source_hash,
                source_bytes=source_size,
                markdown_bytes=destination.stat().st_size,
                converter="Microsoft MarkItDown",
                converter_version=converter_version,
                updated_at=datetime.now(timezone.utc).isoformat(),
            )
            if manifest is not None:
                update_manifest(manifest, result)
            return result
        if not force:
            raise FileExistsError(
                f"output already exists or source changed: {destination} "
                "(use --force to replace it)"
            )

    markdown_body = extract_markdown(source)
    markdown = markdown_body
    if not no_frontmatter:
        markdown = (
            "---\n"
            f"source_file: {yaml_string(source.name)}\n"
            f"source_sha256: {yaml_string(source_hash)}\n"
            f"source_bytes: {source_size}\n"
            'conversion_engine: "Microsoft MarkItDown"\n'
            f"conversion_engine_version: {yaml_string(converter_version)}\n"
            "---\n\n"
            + markdown_body
        )
    write_atomic(destination, markdown)

    result = ConversionResult(
        status="converted",
        source_path=str(source),
        output_path=str(destination),
        source_sha256=source_hash,
        source_bytes=source_size,
        markdown_bytes=destination.stat().st_size,
        converter="Microsoft MarkItDown",
        converter_version=converter_version,
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    if manifest is not None:
        update_manifest(manifest, result)
    if len(markdown_body.strip()) < 200:
        print(
            "warning: extracted content is unusually short; check whether the PDF is scanned or image-only",
            file=sys.stderr,
        )
    return result


def main() -> int:
    args = parse_args()
    try:
        result = convert_pdf(
            args.input_pdf,
            args.output_md,
            force=args.force,
            skip_unchanged=args.skip_unchanged,
            no_frontmatter=args.no_frontmatter,
            manifest=args.manifest,
        )
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{result.status.upper()}\t{result.output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
