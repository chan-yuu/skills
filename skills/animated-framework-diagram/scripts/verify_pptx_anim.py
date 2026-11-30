#!/usr/bin/env python3
"""Validate OOXML <p:timing> animations in a .pptx, verify 100% animation survival
across LibreOffice ODP round-trip, and render 200-dpi PNG previews for visual QA.

Usage:
  verify_pptx_anim.py <input.pptx> [preview_dir]
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main"}


def check_pptx_ooxml(pptx_path: Path) -> list[tuple[str, int, int, int]]:
    results = []
    with zipfile.ZipFile(pptx_path) as z:
        slides = sorted(n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n))
        notes = sorted(n for n in z.namelist() if re.match(r"ppt/notesSlides/notesSlide\d+\.xml$", n))
        print(f"PPTX: {pptx_path.name} (slides={len(slides)}, notesSlides={len(notes)})")
        assert slides, "No slide XML found in PPTX"
        for s in slides:
            root = ET.fromstring(z.read(s))
            all_spids = {el.attrib["id"] for el in root.findall(".//p:cSld/p:spTree//p:cNvPr", NS)}
            clicks = len(root.findall(".//p:timing//p:cTn[@nodeType='clickEffect']", NS))
            withs = len(root.findall(".//p:timing//p:cTn[@nodeType='withEffect']", NS))
            bld = [el.attrib["spid"] for el in root.findall(".//p:timing/p:bldLst/p:bldP", NS)]
            tgts = {el.attrib["spid"] for el in root.findall(".//p:timing//p:spTgt", NS)}
            missing = tgts - all_spids
            assert not missing, f"{s}: missing target spids {missing}"
            assert len(bld) == len(set(bld)), f"{s}: duplicate bldP entries"
            assert set(bld) == tgts, f"{s}: bldLst spids != animation target spids"
            assert clicks + withs == len(bld), f"{s}: click({clicks})+with({withs}) != bld({len(bld)})"
            print(f"  [OK] {s}: clicks={clicks}, withEffect={withs}, animated={len(bld)}/{len(all_spids)}")
            results.append((s, clicks, withs, len(bld)))
    return results


def check_odp_and_render(pptx_path: Path, expected: list[tuple[str, int, int, int]], preview_dir: Path | None) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "odp", "--outdir", str(tmp_path), str(pptx_path)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        odp = tmp_path / f"{pptx_path.stem}.odp"
        with zipfile.ZipFile(odp) as z:
            c = z.read("content.xml").decode("utf-8")
        pages = re.findall(r"<draw:page\b.*?</draw:page>", c, flags=re.S)
        assert len(pages) == len(expected), f"ODP page count mismatch: {len(pages)} vs {len(expected)}"
        for idx, (pg, (_, exp_c, exp_w, exp_tot)) in enumerate(zip(pages, expected), 1):
            oc = len(re.findall(r'presentation:node-type="on-click"', pg))
            ow = len(re.findall(r'presentation:node-type="with-previous"', pg))
            fades = len(re.findall(r"ooo-entrance-fade-in", pg))
            wipes = len(re.findall(r"ooo-entrance-wipe", pg))
            assert oc == exp_c and ow == exp_w, f"Page {idx} ODP mismatch: got ({oc},{ow}), expected ({exp_c},{exp_w})"
            assert fades + wipes == exp_tot, f"Page {idx} ODP effects mismatch: {fades}+{wipes} != {exp_tot}"
            print(f"  [OK] ODP round-trip page {idx}: on-click={oc}, with-prev={ow}, fades={fades}, wipes={wipes}")

        if preview_dir is not None:
            preview_dir.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", str(tmp_path), str(pptx_path)],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            pdf = tmp_path / f"{pptx_path.stem}.pdf"
            prefix = preview_dir / f"{pptx_path.stem}_slide"
            subprocess.run(
                ["pdftoppm", "-png", "-r", "200", str(pdf), str(prefix)],
                check=True,
            )
            imgs = sorted(preview_dir.glob(f"{pptx_path.stem}_slide*.png"))
            print(f"  [OK] Rendered {len(imgs)} preview PNG(s) in {preview_dir}: {[p.name for p in imgs]}")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: verify_pptx_anim.py <input.pptx> [preview_dir]", file=sys.stderr)
        sys.exit(2)
    pptx_path = Path(sys.argv[1]).resolve()
    preview_dir = Path(sys.argv[2]).resolve() if len(sys.argv) >= 3 else None
    exp = check_pptx_ooxml(pptx_path)
    check_odp_and_render(pptx_path, exp, preview_dir)


if __name__ == "__main__":
    main()
