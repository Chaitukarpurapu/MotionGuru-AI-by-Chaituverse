"""Extract one or more SFX ZIP packs safely into gitignored sfx_pack/ and build fast search index."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from engine.audio.pack_importer import build_pack_index, extract_sfx_zip


def main() -> None:
    parser = argparse.ArgumentParser(description="Import external SFX ZIP pack into local MotionGuru Sound Vault")
    parser.add_argument("zips", nargs="*", help="One or more ZIP files to extract into sfx_pack/")
    args = parser.parse_args()

    results = []
    for z in args.zips:
        results.append(extract_sfx_zip(Path(z)))
    idx = build_pack_index()
    print(json.dumps({"extracted_archives": results, "total_indexed": idx["count"], "categories": idx["categories"]}, indent=2))


if __name__ == "__main__":
    main()
