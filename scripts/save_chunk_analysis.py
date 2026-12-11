#!/usr/bin/env python3
"""Validate and save one ChatGPT chunk-analysis JSON file. Standard-library only."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("The top-level JSON value must be an object.")
    return value


def atomic_write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def require_string(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{key}' must be a non-empty string.")
    return value.strip()


def require_list(data: dict[str, Any], key: str) -> list:
    value = data.get(key)
    if not isinstance(value, list):
        raise ValueError(f"'{key}' must be an array.")
    return value


def validate_analysis(analysis: dict[str, Any], chunk: dict[str, Any], source_hash: str, chunk_text: str) -> None:
    expected_id = chunk.get("chunk_id")
    actual_id = require_string(analysis, "chunk_id")
    if actual_id != expected_id:
        raise ValueError(f"chunk_id mismatch: expected {expected_id}, got {actual_id}.")
    if require_string(analysis, "source_sha256") != source_hash:
        raise ValueError("source_sha256 does not match the current manifest. Re-analyze the current source.")
    require_string(analysis, "summary")
    allowed_paragraphs = set(chunk.get("paragraph_ids", []))
    if not allowed_paragraphs:
        raise ValueError(f"{expected_id} has no paragraph_ids in the manifest.")

    list_fields = {
        "learning_points": ("text",),
        "key_facts": ("claim", "evidence_quote"),
        "terms": ("term", "definition"),
        "procedures": ("step", "description"),
        "cautions": ("text",),
        "open_questions": ("question", "reason"),
    }
    for field, required_text_fields in list_fields.items():
        items = require_list(analysis, field)
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                raise ValueError(f"{field}[{index}] must be an object.")
            for text_field in required_text_fields:
                require_string(item, text_field)
            refs = item.get("paragraph_ids")
            if not isinstance(refs, list) or not refs:
                raise ValueError(f"{field}[{index}].paragraph_ids must be a non-empty array.")
            if not all(isinstance(ref, str) for ref in refs):
                raise ValueError(f"{field}[{index}].paragraph_ids must contain strings.")
            unknown = sorted(set(refs) - allowed_paragraphs)
            if unknown:
                raise ValueError(f"{field}[{index}] refers to paragraph IDs outside {expected_id}: {unknown}")
    for index, item in enumerate(analysis["key_facts"]):
        if item.get("kind", "fact") not in ("fact", "interpretation"):
            raise ValueError(f"key_facts[{index}].kind must be 'fact' or 'interpretation'.")
        if item["evidence_quote"] not in chunk_text:
            raise ValueError(f"key_facts[{index}].evidence_quote was not found verbatim in the chunk file.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and save one ChatGPT chunk-analysis JSON file.")
    parser.add_argument("analysis", help="Path to the analysis JSON exported from ChatGPT")
    parser.add_argument("--manifest", default="input/processed/manifest.json")
    parser.add_argument("--output-dir", default="input/processed/analysis/chunk_cards")
    parser.add_argument("--mark-reviewed", action="store_true",
                        help="Mark the chunk as analyzed (reviewed) instead of analysis_saved.")
    parser.add_argument("--force", action="store_true", help="Replace an existing analysis JSON")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).expanduser().resolve()
    analysis_path = Path(args.analysis).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    if not manifest_path.is_file():
        parser.error(f"Manifest not found: {manifest_path}")
    if not analysis_path.is_file():
        parser.error(f"Analysis JSON not found: {analysis_path}")

    try:
        manifest = load_json(manifest_path)
        analysis = load_json(analysis_path)
        chunks = manifest.get("chunks")
        if not isinstance(chunks, list):
            raise ValueError("Manifest 'chunks' must be an array.")
        chunk_id = require_string(analysis, "chunk_id")
        matches = [item for item in chunks if item.get("chunk_id") == chunk_id]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one manifest entry for {chunk_id}; found {len(matches)}.")
        chunk = matches[0]
        source_hash = require_string(manifest, "source_sha256")
        chunk_file = manifest_path.parent / chunk.get("file", "")
        if not chunk_file.is_file():
            raise ValueError(f"Chunk source file not found: {chunk_file}")
        chunk_text = chunk_file.read_text(encoding="utf-8-sig")
        validate_analysis(analysis, chunk, source_hash, chunk_text)

        destination = output_dir / f"{chunk_id}.json"
        if destination.exists() and not args.force:
            raise ValueError(f"Analysis already exists: {destination}. Use --force to replace it.")
        saved_at = datetime.now(timezone.utc).isoformat()
        analysis["saved_at"] = saved_at
        analysis["analysis_schema_version"] = "1.0"
        payload = json.dumps(analysis, ensure_ascii=False, indent=2) + "\n"
        destination.parent.mkdir(parents=True, exist_ok=True)
        temp = destination.with_suffix(destination.suffix + ".tmp")
        temp.write_text(payload, encoding="utf-8")
        temp.replace(destination)

        chunk["status"] = "analyzed" if args.mark_reviewed else "analysis_saved"
        chunk["analysis_file"] = Path(os.path.relpath(destination, manifest_path.parent)).as_posix()
        chunk["analysis_sha256"] = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        chunk["analysis_saved_at"] = saved_at
        if args.mark_reviewed:
            chunk["reviewed_at"] = saved_at
        else:
            chunk.pop("reviewed_at", None)
        atomic_write_json(manifest_path, manifest)
        print(f"Saved analysis: {destination}")
        print(f"Updated {chunk_id} status: {chunk['status']}")
        print(f"Manifest: {manifest_path}")
        return 0
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
