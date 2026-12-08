---
name: pdf-to-markdown
description: Convert local PDF files into clean, model-friendly Markdown with Microsoft MarkItDown. Use when a user wants PDF content extracted to .md for an LLM, knowledge base, search, summarization, or downstream text analysis; do not use when pixel-perfect page reproduction is the goal.
---

# PDF to Markdown

Convert PDFs locally with Microsoft MarkItDown and produce UTF-8 Markdown that preserves useful document structure such as headings, lists, links, and tables.

## Local execution

Use the converters in this skill's scripts directory. Select a local Python interpreter and use its full path for setup and conversion. The Codex workspace Python is suitable when available. The Windows web interface has a separate launcher and is optional.

## Workflow

1. Confirm the input is a local `.pdf` file and choose a user-facing `.md` output path. For collections, default to a dedicated `converted-md/` directory. Never overwrite an existing output unless the user explicitly requested replacement.
2. Use the same Python interpreter for setup and conversion. The persistent packages live under the skill directory in runtime/python-312 for Python 3.12. Adjust the directory name to match your Python version.
3. Run the existing environment check first:

   ```powershell
   & '<python-executable>' -X utf8 '<skill-root>/scripts/shared_runtime.py'
   ```

   On `READY`, proceed directly to conversion. Do not run pip, upgrades, or recreate an environment on normal use. Both conversion scripts automatically load this shared package directory, without relying on `PYTHONPATH` (which some bundled interpreters ignore).

   Only on first setup, when the shared directory is absent, install the pinned PDF requirements once using that same interpreter (example for Python 3.12):

   ```powershell
   & '<python-executable>' -X utf8 -m pip install --target '<skill-root>/runtime/python-312' -r '<skill-root>/requirements.txt'
   ```

   Honor filesystem/network permissions for setup. Never install dependencies into task-specific `tmp`, `.task-deps`, or a new per-task environment. If an existing environment fails to import, inspect the exact error and read permissions before suggesting repair; an import failure alone does not mean packages are missing. Do not delete or reinstall the environment automatically. A Python major/minor change requires an explicit one-time environment setup; an ordinary new chat or working folder does not.
4. For one PDF, run the bundled converter:

   ```powershell
   & '<python-executable>' -X utf8 '<skill-root>/scripts/convert_pdf.py' INPUT.pdf OUTPUT.md
   ```

   Use `--skip-unchanged` to reuse an output whose recorded SHA-256 still matches the source. Add `--force` only when replacement of a changed output is authorized. Add `--manifest PATH` to maintain a JSONL document index. Add `--no-frontmatter` only when the user wants the raw MarkItDown body; hash-based skipping is unavailable without frontmatter.
5. For a directory of PDFs, run:

   ```powershell
   & '<python-executable>' -X utf8 '<skill-root>/scripts/convert_pdfs.py' PDF_FOLDER converted-md --recursive
   ```

   Batch mode preserves relative subdirectories, skips unchanged documents, writes `converted-md/index.jsonl`, and reports source/output sizes. Add `--force-changed` only when changed Markdown files may be replaced.
6. Inspect the resulting Markdown, not merely the exit code. Confirm it is non-empty, readable as UTF-8, and retains meaningful headings, lists, tables, links, footnotes, and figure captions present in the source. Remove obvious repeated extraction noise only when doing so cannot change meaning.
7. Report the output path, converted/skipped/failed counts, source and Markdown sizes, and any fidelity limitations. When the PDF is complex, spot-check relevant rendered pages against the Markdown.

## Storage and Context Management

- Keep collection outputs together in `converted-md/` with `index.jsonl`. The index records the source and Markdown paths, SHA-256, byte sizes, converter version, status, and update time.
- Prefer `--skip-unchanged` rather than creating duplicate Markdown files. A matching source hash is the authority for reuse; filenames and modification timestamps alone are insufficient.
- Never load every converted Markdown file into the model automatically. Inspect the index, filenames, headings, or search results first, then read only files relevant to the user's question.
- For a very large document, search the full Markdown and read relevant sections before considering chunk files. Do not split every document preemptively.
- For a one-time analysis, place outputs in the task's temporary workspace. Ask before deleting generated Markdown; never delete source PDFs. Keep durable outputs only when the user wants to reuse them.
- Do not compress active Markdown collections by default. Plain Markdown is usually small and searchable; archive inactive collections only when the user requests it.

## Scanned and Complex PDFs

- Treat very short, empty, or nonsensical output as a likely scanned/image-only PDF or extraction failure.
- Do not silently upload documents to an OCR or cloud service. Explain the limitation and obtain authorization before using MarkItDown OCR plugins, Azure Document Intelligence, Azure Content Understanding, or any other external service; disclose likely cost and privacy implications.
- Multi-column layouts, mathematical notation, nested tables, handwriting, and text embedded in figures may require manual correction or OCR. Preserve uncertainty rather than inventing missing text.

## Output Quality

- Keep the source language and wording; do not summarize unless asked.
- Prefer semantic Markdown over visual imitation. Do not add decorative formatting that is absent from the document.
- Keep tables as Markdown when they remain understandable. For tables that cannot be represented reliably, preserve the extracted text and add a concise HTML comment identifying the limitation.
- Keep page numbers only when they convey useful navigation or meaning; remove repeated headers and footers only after verifying they are boilerplate.
- Never include secrets, credentials, or cloud endpoints in the Markdown frontmatter.

## Script

Use [scripts/convert_pdf.py](scripts/convert_pdf.py) for deterministic single-file conversion. It validates the PDF signature, records a SHA-256 in frontmatter, skips unchanged outputs when requested, updates an optional JSONL manifest, writes UTF-8 Markdown atomically, refuses accidental overwrite, and warns when extraction is suspiciously sparse.

Use [scripts/convert_pdfs.py](scripts/convert_pdfs.py) for directory conversion. It preserves relative paths, maintains `index.jsonl`, continues past individual failures, and prints aggregate file counts and byte sizes.
