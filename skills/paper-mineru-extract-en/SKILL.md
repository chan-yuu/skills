---
name: paper-mineru-extract-en
description: Extract a paper (local PDF, arXiv/paper URL) with the MinerU precision API (token preconfigured) and produce ONE verified, clean English full-text Markdown of the original paper, with references and other non-essential back matter removed. Trigger when the user provides a paper PDF/URL and asks for MinerU recognition, the paper's original-text Markdown (English, references removed), or formula/table/algorithm verification against images and PDF. Recognition + verification only — do NOT use for translation, prerequisite theory, equation deep dives, data-flow diagrams, experiment/innovation analysis (use paper-mineru-analysis-en for those).
---

# MinerU Paper Clean Extract (EN)

## Goal

Paper in → MinerU precision API recognition (token preconfigured in the bundled script) → verify formulas/tables/algorithms against `extract/images/` and the original PDF → output ONE clean English Markdown of the paper's own text with references and non-essential sections removed. Recognition + verification only. No translation, no analysis.

## Scope Limits (hard)

This skill produces ONLY:

1. MinerU extraction artifacts under `<slug>_mineru_api/`
2. `<slug>_en.md` — the verified, clean English original text
3. `<slug>_mineru_api/verification_notes.md` — a short log of what was verified and fixed

Do NOT produce (user explicitly excluded these): full translation, prerequisite theory, equation-by-equation commentary, data-flow/interface diagrams, experiment analysis, innovation/limitations analysis, follow-up questions. If the user wants those, point them to `paper-mineru-analysis-en`. Never add commentary, summaries, or interpretation inside `<slug>_en.md` — it must contain the paper's own text only.

## Fixed API Token

- The MinerU API token is fixed (embedded) in `scripts/mineru_api.py` as `DEFAULT_TOKEN`, per user configuration. Do not move it or duplicate it elsewhere.
- Always call the API through the script. Never copy the token into reports, logs, output Markdown, other scripts, or chat.
- If the API returns `A0202` / `A0211` (bad/expired token), stop and ask the user to rotate it. Do not guess.

## Extraction Workflow

1. Identify the source: local PDF path, arXiv URL (use the pdf link, e.g. `https://arxiv.org/pdf/XXXX.XXXXX`), or paper URL.
   - If MinerU output already exists in the target directory (`<slug>_mineru_api/extract/full.md`), skip the API and go straight to verification.
2. Run the bundled script (path relative to this skill's base directory; use the absolute path shown):

   ```bash
   python3 /home/cyun/.claude/skills/paper-mineru-extract-en/scripts/mineru_api.py run --pdf /path/to/paper.pdf
   # or
   python3 /home/cyun/.claude/skills/paper-mineru-extract-en/scripts/mineru_api.py run --url https://arxiv.org/pdf/XXXX.XXXXX
   ```

   Defaults: `model_version=vlm`, `enable_formula=true`, `enable_table=true`, `is_ocr=true`, `language=en`, `extra_formats=html`. Useful flags: `--language <code>` for non-English sources (then ask the user how to handle non-English text, since translation is out of scope), `--page-ranges "1-20"`, `--out DIR`.

   The script submits the task (local files go through the upload-URL batch flow), polls until done, downloads `mineru_result.zip`, unzips to `<slug>_mineru_api/extract/`, and writes `<slug>_mineru_api/api_record.json`. If it times out, re-check with `status --task-id <id>` or `status --batch-id <id>`.
3. Inventory before touching content: count pages, text blocks, equations, tables, figures, charts, and algorithm/pseudocode blocks from `extract/*_content_list.json`; note file paths and page numbers. `image` blocks that belong to removed back matter (author-bio photos, logos) are dropped together with it — state that accounting in `verification_notes.md` so figure counts reconcile (content-list figure blocks = delivered images + removed back-matter images).

## Batch / Parallel Processing (multiple papers)

When more than one paper is in scope, process them **in parallel** — one independent headless Claude session per paper — never serially. This is the user's hard requirement for this workflow.

**Per-paper mechanism** (the unattended equivalent of "cd to the folder → open claude → trust the project → type `/<skill>`"):

```bash
cd "<paper_dir>"
claude -p "/paper-mineru-extract-en <pdf_abs_path>" --permission-mode bypassPermissions --verbose 2>&1 | tee run.log
```

- `-p` (print/headless) mode: the workspace trust dialog is skipped automatically — no manual "trust this folder" step is needed.
- `--permission-mode bypassPermissions` removes all tool-permission prompts (required for unattended runs).
- The leading `/<skill>` expands this skill inside the nested session, which then runs the normal single-paper workflow above.

**Bundled scripts** (this skill's `scripts/`):

- `batch_run_skill.sh <pdf> [skill]` — run ONE paper (default skill: `paper-mineru-extract-en`): cds to the PDF's directory, invokes the headless command above, writes `<folder>/batch_<skill>_<slug>_<ts>.log`, then checks `<slug>_mineru_api/<slug>_en.md`. Exit codes: `0` ok / `1` deliverable present but non-zero exit / `2` failed.
- `batch_run_all.sh [--root DIR] [skill] [-j N] [--force]` — run a whole batch: scans `DIR` (default: current directory) for numbered folders (`1/`, `2/`, …) each holding one PDF, and launches them **all in parallel by default** (one headless session per paper); `-j N` caps concurrency (`-j 1` = serial); folders whose `<slug>_mineru_api/<slug>_en.md` already exists are skipped unless `--force`. Writes a `batch_all_<skill>_<ts>.log` summary into `DIR`. Works for any paper skill — e.g. pass `paper-mineru-analysis-en`. Prints a `[done] …` line (folder, result ✅/⚠️/❌, exit code, elapsed time, papers remaining) the moment each paper finishes — live progress in the terminal and in the summary log.
- `batch_status.sh [--root DIR]` — read-only progress snapshot at any time: per folder ✅ done / ⏳ running / ❌ not finished. Safe to run while a batch is in flight.

**Convention**: a paper batch lives as numbered folders under a papers root — one PDF per folder (e.g. `论文/个人讨论会-1/paper/3/2308.12517v4.pdf`). Each folder is self-contained; all artifacts and logs stay inside it. Re-running the batch is always safe: completed folders are skipped, and an interrupted folder that already has `extract/full.md` proceeds straight to verification without another API call.

Example:

```bash
/home/cyun/.claude/skills/paper-mineru-extract-en/scripts/batch_run_all.sh \
  --root "/home/cyun/Documents/my_doc/论文/个人讨论会-1/paper"
```

## Input Priority

1. `extract/full.md` — main text source.
2. `extract/*_content_list.json` (v1 and v2 if present) — block types, pages, image paths, equation/table associations.
3. `extract/images/` — visual truth for equations, tables, figures, algorithms.
4. Original PDF — final authority when sources disagree. When a block has no image path, render the page with e.g. `pdftoppm -png -r 150 -f <n> -l <n> paper.pdf <slug>_mineru_api/verify_pages/page` into `<slug>_mineru_api/verify_pages/`.

## Mandatory Verification (before writing `<slug>_en.md`)

Enumerate every `equation`, `table`, `image`, `chart`, and algorithm/code block from the content list, then check each one:

- **Equations**: compare the Markdown LaTeX against the block image (or rendered PDF page) — operators, Greek letters, sub/superscripts, transposes (⊤), norms, summation bounds, matrix dimensions, equation numbers.
- **Tables**: compare the Markdown/HTML table against the table image and the PDF — headers, row/column names, numbers, decimals, units, best-value bolds, averages.
- **Algorithms**: indentation, loop structure, inputs/outputs, variable names, stopping conditions.
- **Figures**: caption present and matching the PDF; every image link in the finished `<slug>_en.md` resolves **relative to the md's own directory**. Run the existence check from `<slug>_mineru_api/`, never by searching for the filename under `extract/`:
  `cd <slug>_mineru_api && grep -oP '!\[\]\(\K[^)]+' <slug>_en.md | while read -r p; do [ -f "$p" ] || echo "BROKEN $p"; done`

Fix every confirmed recognition error directly in the Markdown you deliver.

Then write `<slug>_mineru_api/verification_notes.md`: a compact table (item — page — source image path — issue — fix) plus an "unresolved / uncertain" list. If visual verification could not be performed for a block, say so explicitly there.

## Deliverable: `<slug>_en.md`

Location: `<slug>_mineru_api/<slug>_en.md`.

**Keep** (original wording, terminology, symbols, order, and numbering):

- Title, authors/affiliation line, abstract, all body sections in original order and numbering.
- Figure/table captions and their images (`![](extract/images/...)`, relative to the md's location). MinerU's `full.md` uses bare `images/<hash>.<ext>` paths (valid only inside `extract/`); the deliverable sits one level higher — **rewrite every image link to `extract/images/<hash>.<ext>`**. Bare `images/...` links will not render next to the md.
- Equations with original equation numbers preserved (`\tag{n}` or the original `(n)`); restore numbers from the PDF if MinerU lost them.
- Tables as Markdown (or embedded HTML for complex grids), algorithm/pseudocode blocks, appendices/supplementary technical content, short data/code availability links.

**Remove** (default; adjust if the user says otherwise):

- References / Bibliography section, Acknowledgments, Funding, Author Contributions, Conflicts of Interest / Competing Interests, Ethics/IRB boilerplate, author bios / footer blocks.

**Formatting rules**:

- No rephrasing, no added commentary, no translation, no summarization.
- Keep in-text citation markers (`[1]`, `(Smith et al., 2020)`) as-is even though the reference list is removed; strip them only if the user asks.
- The ONLY non-paper content allowed is a single HTML comment at the top:
  `<!-- Source: <file/url> | MinerU task: <id> | Extracted: <date> | Artifacts: ./extract/ -->`

## Output Layout

```
<slug>_mineru_api/
├── mineru_result.zip
├── api_record.json
├── extract/                # full.md, *_content_list.json, layout/model json, images/, full.html
├── verify_pages/           # rendered PDF pages used for verification (if needed)
├── verification_notes.md
└── <slug>_en.md
```

## Quality Check

- [ ] MinerU artifacts were actually opened and used (`full.md` + content list + images).
- [ ] Every equation and table checked against its image or PDF page; fixes applied and logged.
- [ ] `<slug>_en.md` contains all body sections in order; references and back matter removed.
- [ ] Equation, figure, and table numbers preserved; every image link resolves when tested from `<slug>_mineru_api/` (per-link existence check, not a filename search under `extract/`).
- [ ] No translation, theory, analysis, or added commentary anywhere in the output.
- [ ] `verification_notes.md` written, including unresolved items.
- [ ] The token appears in no output file, log, or report.

## Final Report (chat)

Keep it short: artifact paths, block counts, a brief fix table, unresolved items, and the path to `<slug>_en.md`. The deliverable is the file, not chat prose.
