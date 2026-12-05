# -*- coding: utf-8 -*-
"""Render master/one_pager.html from content.json (single source of truth).

Run: python tools/render_master.py
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
CONTENT = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
OUT = ROOT / "master" / "one_pager.html"
e = html.escape

blocks = CONTENT["blocks"]
b = {x["id"]: x for x in blocks}


def items_html(items: list[str], cls: str) -> str:
    return "\n".join(f'        <li class="{cls}">{e(i)}</li>' for i in items)


def core_values_html() -> str:
    out = []
    for it in b["B2"]["items"]:
        out.append(
            '        <div class="value">'
            f'<span class="vnum">{e(it["n"])}</span>'
            f'<div><div class="vtitle">{e(it["title"])}</div>'
            f'<div class="vbody">{e(it["body"])}</div></div></div>'
        )
    return "\n".join(out)


CSS = """
:root{
  --ink:#16243A; --accent:#C0563A; --muted:#5B6B80; --line:#C9D2DE;
  --paper:#FFFFFF; --panel:#F4F7FA; --head-size:9.5pt; --body-size:9pt;
}
@page{ size:A4 portrait; margin:0; }
*{box-sizing:border-box;}
html,body{margin:0;padding:0;}
body{
  font-family:"Noto Sans SC","Microsoft YaHei",Arial,sans-serif;
  color:var(--ink); background:var(--paper);
  -webkit-print-color-adjust:exact; print-color-adjust:exact;
}
.page{
  width:210mm; height:297mm; padding:14mm 15mm 12mm 15mm;
  display:flex; flex-direction:column; gap:3.2mm; position:relative;
}
header{border-bottom:1.6pt solid var(--ink); padding-bottom:2.6mm;}
.kicker{font-size:7.6pt; letter-spacing:2.2pt; color:var(--accent); font-weight:700;}
h1{font-size:19pt; line-height:1.15; margin:1.4mm 0 0.8mm; font-weight:800;}
.sub{font-size:9.2pt; color:var(--muted); margin:0;}
.block{break-inside:avoid;}
.h{font-size:var(--head-size); letter-spacing:1.3pt; color:var(--accent);
   font-weight:800; margin:0 0 1.6mm; padding-bottom:1mm; border-bottom:0.5pt solid var(--line);}
.prop{font-size:12pt; line-height:1.35; font-weight:700; margin:0;}
.values{display:flex; gap:3mm;}
.value{flex:1; background:var(--panel); border-top:2pt solid var(--accent);
       padding:2.2mm 2.4mm; display:flex; gap:2mm;}
.vnum{font-size:11pt; font-weight:800; color:var(--accent); line-height:1;}
.vtitle{font-size:9.6pt; font-weight:800; margin-bottom:0.8mm;}
.vbody{font-size:8.2pt; line-height:1.35; color:var(--muted);}
ul{margin:0; padding-left:4.2mm;}
li{font-size:var(--body-size); line-height:1.42; margin-bottom:0.9mm;}
.split{display:flex; gap:4mm;}
.split > div{flex:1;}
.online-tags{font-size:8pt; color:var(--muted); line-height:1.5;}
.contact-grid{display:grid; grid-template-columns:1fr 1fr; gap:0.6mm 4mm;}
.contact-grid li{list-style:none; padding-left:0; font-size:8.4pt; margin-bottom:0.5mm;}
footer{margin-top:auto; border-top:0.5pt solid var(--line); padding-top:2mm;
       display:flex; justify-content:space-between; gap:4mm; align-items:flex-end;}
.disc{font-size:7pt; color:var(--muted); line-height:1.35; max-width:150mm;}
.tag{font-size:7pt; letter-spacing:1pt; color:var(--accent); font-weight:700;}
@media print{ .page{width:210mm;height:297mm;} }
"""


def main() -> None:
    body = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{e(CONTENT['doc']['title'])}</title>
<style>{CSS}</style></head><body>
<div class="page">
  <header>
    <div class="kicker">MEMBERSHIP SPACE PLATFORM · EXTERNAL INTRODUCTION</div>
    <h1>{e(CONTENT['doc']['title'])}</h1>
    <p class="sub">{e(CONTENT['doc']['subtitle'])}</p>
  </header>

  <section class="block" data-block="B1">
    <div class="h">B1 · {e(b['B1']['heading'])}</div>
    <p class="prop">{e(b['B1']['lines'][0])}</p>
  </section>

  <section class="block" data-block="B2">
    <div class="h">B2 · {e(b['B2']['heading'])}</div>
    <div class="values">
{core_values_html()}
    </div>
  </section>

  <div class="split">
    <section class="block" data-block="B3">
      <div class="h">B3 · {e(b['B3']['heading'])}</div>
      <ul>
{items_html(b['B3']['items'], 'benefit')}
      </ul>
    </section>
    <section class="block" data-block="B4">
      <div class="h">B4 · {e(b['B4']['heading'])}</div>
      <ul>
{items_html(b['B4']['items'], 'fit')}
      </ul>
    </section>
  </div>

  <div class="split">
    <section class="block" data-block="B5">
      <div class="h">B5 · {e(b['B5']['heading'])}</div>
      <ul>
{items_html(b['B5']['items'], 'step')}
      </ul>
    </section>
    <section class="block" data-block="B6">
      <div class="h">B6 · {e(b['B6']['heading'])}</div>
      <ul class="contact-grid">
{items_html(b['B6']['items'], 'contact')}
      </ul>
    </section>
  </div>

  <footer>
    <div class="disc">{e(CONTENT['doc']['disclaimer'])}</div>
    <div class="tag">FICTIONAL DATA VERSION</div>
  </footer>
</div>
</body></html>
"""
    OUT.write_text(body, encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT))
    print("blocks", len(blocks), "bytes", len(body.encode("utf-8")))


if __name__ == "__main__":
    main()
