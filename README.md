# External One-Pager — Fictional Data Version

A4 portrait one-pager for business-development and partner communication. All figures are obvious `XX` placeholders; no real client, person, brand or contact data.

## Files

| File | Purpose |
|---|---|
| `content.json` | Single source of truth: 6 blocks B1..B6, copy and placeholder list. |
| `master/one_pager.html` | Editable HTML master (A4, CSS-variable driven). Change copy here or in `content.json` then re-render. |
| `Membership One-Pager.fig` | Editable Figma source: A4 frame, 6 blocks, every block is an editable text layer with a BLOCK_ prefix. Source of truth for design edits. |
| `evidence/one_pager_a4.pdf` | Print-ready A4 export, 1 page, 595×842 pt. |
| `placeholder_registry.csv` | 9 tokens: token, block_id, replaced_by, owner, status=placeholder. |
| `manifest.json` | Block ids/keys, word counts, disclaimer, page geometry. |
| `fig_build/{code.js,manifest.json,ui.html}` | Figma plugin that builds the .fig (rebuild instructions below). |
| `tools/render_master.py` | Renders `master/one_pager.html` from `content.json`. |
| `tools/verify_gates.py` | 11 gates covering the 3 acceptance criteria + confidentiality. |
| `tools/verify_fig_offline.py` | Deterministic offline .fig container/build-report/plugin-source check (stdlib only). |
| `verification/VERIFICATION.md` | Real command outputs with environment and versions. |
| `verification/gate_log.txt` | Raw stdout of the 11-gate suite. |

## Rebuild

```bash
python tools/render_master.py
chrome --headless --print-to-pdf=evidence/one_pager_a4.pdf master/one_pager.html
python tools/verify_gates.py
```

Python 3.13.14, Windows; Chrome headless for PDF; no third-party Python packages required for verification (stdlib only).

## Rebuild the .fig (Figma desktop)

1. Figma desktop → File → Plugins → Development → New Plugin… → Link existing plugin → select `fig_build/manifest.json`.
2. Open a new blank Figma file.
3. Plugins → Development → **S1-BRAND-019 One-Pager Builder v1**.
4. Plugin creates page `One-Pager A4` with the A4 frame and 6 editable block frames, plus page `Build Report v1` recording `FINAL done, errors=0 blocks=6 text_layers=... placeholders=9`.
5. File → Save as… → save into this directory as `Membership One-Pager.fig`.

Do not flatten text to images — every block must stay an editable text layer.

## Acceptance criteria mapping

1. **6 content blocks** — `manifest.json` block_ids B1..B6; `verify_gates.py` G1/G1b/G1c/G1d.
2. **Clearly placeholder data** — 9 `XX` tokens registered in `placeholder_registry.csv`; on-page disclaimer; G2/G2b/G2c.
3. **Editable source** — Figma text layers per block (G3) plus HTML master; print PDF is export only (G3b).

## Scope

One revision covers block copy, placeholder tokens and layout within this ticket. No real data, no client name, no stock assets, no platform implementation.
