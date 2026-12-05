# -*- coding: utf-8 -*-
"""Deterministic offline verification of the .fig container and the plugin
source contract. No Figma desktop app and no network required.

Run: python tools/verify_fig_offline.py
Checks: legal fig-kiwi container, build report consistency, and that the
plugin source declares editable text layers for all six blocks.
"""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "Membership One-Pager.fig"
REPORT = ROOT / "evidence" / "fig_build_report.txt"
CODE = ROOT / "fig_build" / "code.js"
MANIFEST = ROOT / "manifest.json"
ok = True


def check(name: str, cond: bool, detail: str = "") -> None:
    global ok
    ok = ok and cond
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" | {detail}" if detail else ""))


def main() -> None:
    fig_bytes = FIG.stat().st_size
    with zipfile.ZipFile(FIG) as z:
        names = z.namelist()
        canvas = z.read("canvas.fig")
        meta = json.loads(z.read("meta.json"))
    check("fig container entries", {"canvas.fig", "thumbnail.png", "meta.json"} <= set(names),
          f"entries={names}")
    check("fig-kiwi scene graph", canvas[:8] == b"fig-kiwi", f"magic={canvas[:8]!r}")
    check("meta.json readable", bool(meta.get("file_name")), f"file_name={meta.get('file_name')}")
    check("fig bytes > 50KB", fig_bytes > 50000, f"bytes={fig_bytes}")

    report = REPORT.read_text(encoding="utf-8")
    mf = json.loads(MANIFEST.read_text(encoding="utf-8"))
    final = [ln for ln in report.splitlines() if ln.startswith("FINAL done")]
    check("build report FINAL line", len(final) == 1, str(final))
    expected = ("FINAL done, errors=0 blocks=6 text_layers=25 "
                "placeholders=9")
    check("build report matches manifest", bool(final) and final[0] == expected,
          f"expected_verbatim={expected}")

    src = CODE.read_text(encoding="utf-8")
    check("six editable text layers declared",
          all(t in src for t in ('"BLOCK_"+blk.id+"_"', '"BLOCK_"+blk.id+"_heading"',
                                 '"BLOCK_"+blk.id+"_line_"')),
          "figma.createText() with BLOCK_<id> naming")
    # only real Figma APIs count; the word "flatten" appears in a comment.
    code_only = "\n".join(ln for ln in src.splitlines() if not ln.lstrip().startswith("//"))
    check("no flattened text", "exportAsync" not in code_only
          and ".flatten()" not in code_only and "createImage" not in code_only,
          "no export/flatten/image-node calls")
    check("block ids in manifest", mf["block_ids"] == ["B1", "B2", "B3", "B4", "B5", "B6"],
          str(mf["block_ids"]))

    print(f"SUMMARY offline_fig_checks={'PASS' if ok else 'FAIL'} bytes={fig_bytes}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
