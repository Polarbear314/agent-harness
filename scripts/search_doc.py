#!/usr/bin/env python3
"""Print only the passages of a large file that match a question.

Usage: python3 scripts/search_doc.py <file> "<question>" [--keep 5]

Uses the chunking and ranking in FreeLAB (https://github.com/Polarbear314/freelab).
Clone it next to this repo, or set FREELAB_DIR. Needs Ollama running and
`ollama pull nomic-embed-text`. PDFs also need `pip install pypdf`.

A file is embedded once and cached in .cache/, so later questions are fast.
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FREELAB = Path(os.environ.get("FREELAB_DIR") or ROOT.parent / "freelab").expanduser()
BATCH = 64


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file")
    parser.add_argument("question")
    parser.add_argument("--keep", type=int, default=5, help="passages to print (default 5)")
    args = parser.parse_args()
    if args.keep < 1:
        parser.error("--keep must be at least 1")
    if not (FREELAB / "freelab_core.py").is_file():
        sys.exit(f"FreeLAB not found at {FREELAB}. Clone it there or set FREELAB_DIR.")
    path = Path(args.file)
    if not path.is_file():
        sys.exit(f"No such file: {path}")

    sys.path.insert(0, str(FREELAB))
    import freelab_core as fl

    key = hashlib.sha256(
        path.read_bytes()
        + f"{path.suffix}|{fl.EMBED_MODEL}|{fl.CHUNK_SIZE}|{fl.CHUNK_OVERLAP}".encode()).hexdigest()
    cache = ROOT / ".cache" / "search_doc" / f"{key}.json"
    try:
        if cache.is_file():
            saved = json.loads(cache.read_text(encoding="utf-8"))
        else:
            pages = fl.extract_pages(str(path))
            chunks = fl.chunk_text("\n".join(pages))
            if not chunks:
                sys.exit(f"No text found in {path}")
            vectors = []
            for i in range(0, len(chunks), BATCH):
                vectors += fl.embed(chunks[i:i + BATCH])
            saved = {"chunks": chunks, "vectors": vectors,
                     "pages": fl.chunk_pages(pages) if len(pages) > 1 else None}
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(saved), encoding="utf-8")
        _, top = fl.rank_chunks(args.question, saved["chunks"], saved["vectors"], args.keep)
    except urllib.error.HTTPError as error:
        sys.exit(f"Ollama error {error.code}. Did you run: ollama pull {fl.EMBED_MODEL}?")
    except urllib.error.URLError:
        sys.exit("Cannot reach Ollama. Start it with: ollama serve")
    except ImportError as error:
        sys.exit(f"Missing package for this file type: {error.name}")

    total = len(saved["chunks"])
    print(f"{len(top)} of {total} passages from {path}. The rest was not shown.")
    for score, i in top:
        where = f"page {saved['pages'][i]}, " if saved["pages"] else ""
        print(f"\n[{where}passage {i + 1} of {total}, match {score:.2f}]\n{saved['chunks'][i]}")


if __name__ == "__main__":
    main()
