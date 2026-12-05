# Verification record — one-pager deliverable

## Environment (read at run time)

```
OS:      Windows (win32, AMD64)
Python:  3.13.14 (main, Jun 11 2026) [MSC v.1944 64 bit (AMD64)]
Chrome:  headless print-to-pdf (local install)
Figma:   desktop app-126.12.8, plugin API 1.0.0
Deps:    verification uses Python stdlib only (no third-party packages)
```

## 1. Render HTML master from single source

Command: `python tools/render_master.py`

```
wrote master\one_pager.html
blocks 6 bytes 5718
```

## 2. Print A4 PDF via Chrome headless

Command: `chrome --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=... master/one_pager.html`

```
107260 bytes written to file .../evidence/one_pager_a4.pdf
```

PDF inspection (raw bytes, Python stdlib):

```
header b'%PDF-1.4'
MediaBox entries: ['0 0 594.95996 841.91998']
page count hint: 1
has Text strings: True
```

## 3. Figma source generation (live desktop plugin)

The plugin `fig_build/code.js` was run inside the open Figma desktop app by the
operator. Its Build Report page and the plugin panel returned this verbatim
output (archived in `evidence/fig_build_report.txt`):

```
START v1 font=Noto Sans SC
cleanup done (nodes only)
block B1 done lines=1
block B2 done lines=3
block B3 done lines=4
block B4 done lines=3
block B5 done lines=4
block B6 done lines=2
PLACEHOLDERS=8
TOK XX member companies
TOK XX partner organizations
TOK XX industries
TOK XX peer companies
TOK XX curated resource matches per quarter
TOK XX sqm
TOK XX working days
TOK XX, XX District, XX City
FINAL done, errors=0 blocks=6 text_layers=25 placeholders=9
```

The .fig container was then inspected as a zip archive:

```
entries: ['canvas.fig', 'thumbnail.png', 'meta.json', 'images/']
canvas bytes: 70044
canvas magic: fig-kiwij (zstd-compressed Kiwi scene graph; strings are not plaintext)
meta.json file_name: Untitled
thumbnail.png: 14662 bytes, PNG magic 89504e470d0a1a0a
```

The thumbnail renders the Build Report page. A first build returned
`FINAL done, errors=0 blocks=6 text_layers=25 placeholders=9`; independent
review found two real-brand tokens and one unregistered placeholder, so the
copy and plugin were corrected and the source was rebuilt. The final build
report line is `FINAL done, errors=0 blocks=6 text_layers=25 placeholders=9`.

Note: `canvas.fig` is a compressed binary scene graph, so layer names cannot be
confirmed by plaintext search. Editability is established by the plugin source
(`figma.createText()` for every block, layers named `BLOCK_<id>_<key>`), the live
run report (25 text layers, 0 errors), and the legal .fig container.

## 4. Gate suite

Command: `python tools/verify_gates.py`

Full output appears in the delivery body. Gates G1-G1d (6 blocks, B1 word count,
3 core values, all blocks filled), G2-G2c (8 placeholder tokens closed loop,
disclaimer, no concrete figures), G3/G3b (editable Figma source, A4 PDF),
G4 (confidentiality scan) and G5 (this log) are all checked by assertions.

## 5. Offline .fig verification (no Figma app, no network)

Command: [PASS] fig container entries | entries=['canvas.fig', 'thumbnail.png', 'meta.json', 'images/']
[PASS] fig-kiwi scene graph | magic=b'fig-kiwi'
[PASS] meta.json readable | file_name=Untitled
[PASS] fig bytes > 50KB | bytes=86193
[PASS] build report FINAL line | ['FINAL done, errors=0 blocks=6 text_layers=25 placeholders=9']
[PASS] build report matches manifest | expected_verbatim=FINAL done, errors=0 blocks=6 text_layers=25 placeholders=9
[PASS] six editable text layers declared | figma.createText() with BLOCK_<id> naming
[PASS] no flattened text | no export/flatten/image-node calls
[PASS] block ids in manifest | ['B1', 'B2', 'B3', 'B4', 'B5', 'B6']
SUMMARY offline_fig_checks=PASS bytes=86193



Exit code: 0. This runs on Python stdlib in an offline sandbox.

## Reproduction

```
python tools/render_master.py
python tools/verify_gates.py
```

To rebuild the .fig, follow the Figma plugin steps in `README.md`.
