#!/usr/bin/env python3
"""Split a UTF-8 plain-text lesson into resumable, source-traceable chunks.

Standard-library only. This tool does not read PDF files and does not perform OCR.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_source(path: Path) -> str:
    raw = path.read_text(encoding="utf-8-sig")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    return raw.strip() + "\n"


def is_heading(paragraph: str) -> bool:
    lines = paragraph.strip().splitlines()
    if len(lines) != 1:
        return False
    line = lines[0].strip()
    patterns = [
        r"^#{1,6}\s+.+", r"^第[0-9０-９一二三四五六七八九十百]+[章節部編]\s*.*",
        r"^[0-9０-９]+[.．、]\s*.+", r"^[（(][0-9０-９一二三四五六七八九十]+[）)]\s*.+",
    ]
    return any(re.match(p, line) for p in patterns)


def split_paragraphs(text: str) -> list[dict]:
    blocks = re.split(r"\n\s*\n", text)
    result = []
    cursor = 0
    for block in blocks:
        value = block.strip()
        if not value:
            cursor += len(block) + 2
            continue
        start = text.find(value, cursor)
        if start < 0:
            start = cursor
        end = start + len(value)
        result.append({
            "text": value,
            "start_char": start,
            "end_char": end,
            "paragraph_id": f"p{len(result)+1:04d}",
            "is_heading": is_heading(value),
        })
        cursor = end
    return result


def split_long_paragraph(para: dict, target: int) -> list[dict]:
    """上限を超える段落を文境界（。！？と改行）で安全に分割する。

    元文章の位置情報（start_char/end_char）を保持する。
    """
    text = para["text"]
    if len(text) <= target:
        return [para]
    pieces = []
    start = 0
    while start < len(text):
        end = min(start + target, len(text))
        if end < len(text):
            # 上限以内で最後の文境界を探す
            boundary = max(text.rfind(mark, start, end)
                           for mark in ("。", "！", "？", "\n"))
            if boundary > start:
                end = boundary + 1
        piece = text[start:end].strip()
        if piece:
            offset = text.find(piece, start)
            pieces.append({
                "text": piece,
                "start_char": para["start_char"] + offset,
                "end_char": para["start_char"] + offset + len(piece),
                "paragraph_id": para["paragraph_id"],
                "is_heading": False,
            })
        start = end
    return pieces


def make_chunks(paragraphs: list[dict], target: int, overlap: int) -> list[dict]:
    paragraphs = [piece for para in paragraphs
                  for piece in split_long_paragraph(para, target)]
    chunks = []
    current: list[dict] = []
    current_len = 0
    section = "本文"

    def flush(items: list[dict], title: str):
        if not items:
            return
        body = "\n\n".join(p["text"] for p in items)
        chunks.append({
            "chunk_id": f"chunk_{len(chunks)+1:03d}",
            "title": title,
            "paragraph_ids": [p["paragraph_id"] for p in items],
            "start_char": items[0]["start_char"],
            "end_char": items[-1]["end_char"],
            "text": body,
        })

    for para in paragraphs:
        if para["is_heading"]:
            if current:
                flush(current, section)
                current = []
                current_len = 0
            section = para["text"].lstrip("#").strip()
        size = len(para["text"])
        if current and current_len + size + 2 > target:
            previous = current[:]
            flush(previous, section)
            carry = []
            carry_len = 0
            for old in reversed(previous):
                if carry_len + len(old["text"]) > overlap:
                    break
                carry.insert(0, old)
                carry_len += len(old["text"]) + 2
            current = carry
            current_len = carry_len
        current.append(para)
        current_len += size + 2
    flush(current, section)
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description="Split plain-text lesson into resumable chunks.")
    parser.add_argument("source", help="Input UTF-8 .txt file")
    parser.add_argument("--output", default="input/processed", help="Output directory (default: input/processed)")
    parser.add_argument("--target-chars", type=int, default=7000, help="Approximate target characters per chunk")
    parser.add_argument("--overlap-chars", type=int, default=400, help="Paragraph overlap between chunks")
    parser.add_argument("--force", action="store_true", help="Rebuild output even if it already exists")
    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    out = Path(args.output).expanduser().resolve()
    if not source.is_file():
        parser.error(f"Source file not found: {source}")
    if source.suffix.lower() != ".txt":
        parser.error("Only .txt plain-text input is supported. PDF/OCR is intentionally unsupported.")
    if args.target_chars < 500 or args.overlap_chars < 0 or args.overlap_chars >= args.target_chars:
        parser.error("Use --target-chars >= 500 and 0 <= --overlap-chars < --target-chars.")

    text = read_source(source)
    if not text.strip():
        parser.error("The source text is empty.")
    source_hash = sha256_text(text)
    state_path = out / "manifest.json"
    if state_path.exists() and not args.force:
        old = json.loads(state_path.read_text(encoding="utf-8"))
        if old.get("source_sha256") == source_hash and old.get("target_chars") == args.target_chars and old.get("overlap_chars") == args.overlap_chars:
            print(f"Already processed: {len(old.get('chunks', []))} chunks")
            print(f"Manifest: {state_path}")
            print("Use --force to rebuild, or change the source/settings.")
            return 0
        parser.error(f"Output exists with different source/settings: {out}. Choose another --output or use --force.")

    paragraphs = split_paragraphs(text)
    chunks = make_chunks(paragraphs, args.target_chars, args.overlap_chars)
    out.mkdir(parents=True, exist_ok=True)
    chunk_dir = out / "chunks"
    chunk_dir.mkdir(exist_ok=True)

    manifest_chunks = []
    for chunk in chunks:
        filename = f"{chunk['chunk_id']}.md"
        payload = (
            f"# {chunk['chunk_id']}：{chunk['title']}\n\n"
            f"- 段落ID: {', '.join(chunk['paragraph_ids'])}\n"
            f"- 原文文字範囲: {chunk['start_char']}–{chunk['end_char']}\n"
            f"- 文字数: {len(chunk['text'])}\n\n"
            f"## 原文\n\n{chunk['text']}\n"
        )
        (chunk_dir / filename).write_text(payload, encoding="utf-8")
        manifest_chunks.append({k: v for k, v in chunk.items() if k != "text"} | {
            "file": f"chunks/{filename}",
            "char_count": len(chunk["text"]),
            "status": "pending",
        })

    manifest = {
        "schema_version": "1.0",
        "document_id": source.stem,
        "source_file": str(source),
        "source_sha256": source_hash,
        "total_characters": len(text),
        "paragraph_count": len(paragraphs),
        "target_chars": args.target_chars,
        "overlap_chars": args.overlap_chars,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "chunks": manifest_chunks,
        "notes": [
            "Plain text only; no PDF parsing or OCR.",
            "Chunk overlap may repeat paragraphs. Check paragraph_ids when integrating analysis.",
            "Chunk status is initialized to pending; update it after each analysis is reviewed.",
        ],
    }
    state_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Created {len(chunks)} chunks from {len(text):,} characters.")
    print(f"Output: {out}")
    print(f"Manifest: {state_path}")
    print("Next: review chunks in order and mark each manifest status as analyzed after validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
