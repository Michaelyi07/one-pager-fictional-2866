# -*- coding: utf-8 -*-
"""Independent verification of the one-pager deliverable.

Run: python tools/verify_gates.py
Gates G1-G6 map to the 3 acceptance criteria + confidentiality + editable source.
Prints one PASS/FAIL line per gate and a final summary. Exit 0 only if all pass.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import zipfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
RESULTS: list[tuple[str, bool, str]] = []


def gate(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" | {detail}" if detail else ""))


def all_text() -> str:
    parts = []
    for p in ROOT.rglob("*"):
        if p.is_file() and p.suffix in (".md", ".json", ".csv", ".html", ".js", ".txt"):
            parts.append(p.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(parts)


def main() -> None:
    content = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    blocks = content["blocks"]
    ids = [b["id"] for b in blocks]

    # G1: 6 blocks with exact ids, verbatim keys
    want_ids = ["B1", "B2", "B3", "B4", "B5", "B6"]
    want_keys = ["brand_proposition", "core_values", "member_benefits",
                 "space_online_fit", "join_process", "contact_placeholder"]
    gate("G1 block_count==6 and ids B1..B6",
         len(blocks) == 6 and ids == want_ids
         and manifest.get("block_count") == 6
         and manifest.get("block_ids") == want_ids
         and manifest.get("block_keys") == want_keys,
         f"count={len(blocks)} ids={ids}")

    # G1b: B1 <=25 words, measured
    b1 = blocks[0]["lines"][0]
    wc = len(b1.split())
    gate("G1b B1 one-line <=25 words",
         wc <= 25 and manifest.get("b1_word_count") == wc,
         f"words={wc}")

    # G1c: B2 exactly 3 values
    gate("G1c B2 exactly 3 core values",
         len(blocks[1]["items"]) == 3 and manifest.get("b2_item_count") == 3,
         f"items={len(blocks[1]['items'])}")

    # G1d: every block has non-empty text
    filled = all(
        (len(b.get("lines", [])) + len(b.get("items", []))) > 0 for b in blocks)
    gate("G1d all 6 blocks non-empty", filled, f"blocks={len(blocks)}")

    # G2: registry closed loop (utf-8-sig for BOM)
    with (ROOT / "placeholder_registry.csv").open(encoding="utf-8-sig") as f:
        reg = list(csv.DictReader(f))
    copy = json.dumps(content, ensure_ascii=False)
    reg_tokens = [r["token"] for r in reg]
    missing = [t for t in reg_tokens if t not in copy]
    gate("G2 registry closed loop",
         len(reg) >= 5 and len(set(reg_tokens)) == len(reg_tokens)
         and not missing
         and all(r.get("status") == "placeholder" for r in reg),
         f"rows={len(reg)} unique={len(set(reg_tokens))} missing={missing}")

    # G2b: disclaimer present in copy, html, manifest
    disc = content["doc"]["disclaimer"]
    html_text = (ROOT / "master" / "one_pager.html").read_text(encoding="utf-8")
    gate("G2b disclaimer present",
         disc in html_text and disc in json.dumps(manifest, ensure_ascii=False),
         "disclaimer found in html and manifest")

    # G2c: real-data scan — every digit in copy must be an allowed structural
    # number (01/02/03 value nums, 1..4 step numbers). Fail-closed on any other.
    allowed = {"01", "02", "03", "1", "2", "3", "4", "5", "6"}
    nums = re.findall(r"\d+", copy)
    bad_nums = sorted({n for n in nums if n not in allowed})
    gate("G2c no concrete figures / real data", len(bad_nums) == 0,
         f"all_digits={sorted(set(nums))} disallowed={bad_nums}")

    # G3: editable source — valid .fig (fig-kiwi binary) + build report evidence.
    # canvas.fig is zstd-compressed fig-kiwi; layer names are NOT plaintext, so
    # verification uses: (a) legal .fig container, (b) plugin build report captured
    # from the live Figma run, (c) source code that creates editable text layers.
    figs = list(ROOT.glob("*.fig"))
    fig_ok = False
    detail = "no .fig file"
    if figs:
        fig = sorted(figs)[0]
        try:
            with zipfile.ZipFile(fig) as z:
                names = z.namelist()
                canvas = z.read("canvas.fig")
                meta = z.read("meta.json")
                valid_container = ("canvas.fig" in names and "thumbnail.png" in names
                                   and canvas.startswith(b"fig-kiwi")
                                   and json.loads(meta).get("file_name") is not None)
            report = (ROOT / "evidence" / "fig_build_report.txt")
            plugin_src = (ROOT / "fig_build" / "code.js").read_text(encoding="utf-8")
            report_ok = (report.exists()
                         and "FINAL done, errors=0 blocks=6" in report.read_text(encoding="utf-8"))
            # source creates per-block text layers by name template (not literal ids)
            src_layers = ('"BLOCK_"+blk.id+"_"+blk.key' in plugin_src
                          and '"BLOCK_"+blk.id+"_heading"' in plugin_src
                          and '"BLOCK_"+blk.id+"_line_"' in plugin_src)
            src_text = "figma.createText()" in plugin_src
            fig_ok = valid_container and report_ok and src_layers and src_text
            detail = (f"file={fig.name} bytes={fig.stat().st_size} "
                      f"figkiwi={valid_container} report={report_ok} "
                      f"text_layers_in_source={src_layers and src_text}")
        except Exception as ex:
            detail = f"inspect failed: {ex}"
    gate("G3 editable Figma source (.fig)", fig_ok, detail)

    # G3b: PDF A4 single page
    pdf = ROOT / "evidence" / "one_pager_a4.pdf"
    pdf_ok = False
    pdetail = "no pdf"
    if pdf.exists():
        d = pdf.read_bytes()
        boxes = re.findall(rb"/MediaBox\s*\[([^\]]+)\]", d)
        pages = len(re.findall(rb"/Type\s*/Page[^s]", d))
        a4 = boxes and all(abs(float(x) - v) < 2 for box in boxes
                           for x, v in zip(box.split(), [0, 0, 595, 842]))
        pdf_ok = d.startswith(b"%PDF") and a4 and pages == 1
        pdetail = f"bytes={len(d)} pages={pages} mediabox={boxes[:1]}"
    gate("G3b print-ready A4 PDF (1 page)", pdf_ok, pdetail)

    # G4: confidentiality scan
    txt = all_text()
    banned = ["".join(x) for x in (
        ["会员", "空间平台"], ["茅台"], ["五粮", "液"], ["贵州"],
        ["泸州老", "窖"], ["中", "国烟草"], ["We", "Chat"],
    )]
    hits = [b for b in banned if b.lower() in txt.lower()]
    gate("G4 no real client/brand identifiers", not hits, f"hits={hits}")

    # G5: verification log exists with real command outputs
    vlog = ROOT / "verification" / "VERIFICATION.md"
    gate("G5 verification log present",
         vlog.exists() and len(vlog.read_text(encoding="utf-8")) > 400,
         f"bytes={vlog.stat().st_size if vlog.exists() else 0}")

    ok = all(p for _, p, _ in RESULTS)
    npass = sum(p for _, p, _ in RESULTS)
    print(f"SUMMARY gates={len(RESULTS)} pass={npass} "
          f"blocks=6 placeholders={len(reg)}")
    print(f"PASS {npass}/{len(RESULTS)}" if ok else "FAIL see gates above")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
