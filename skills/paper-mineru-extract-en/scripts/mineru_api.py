#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MinerU precision API helper for the `paper-mineru-extract-en` skill.

The API token is fixed (embedded) below per user configuration.
NEVER print, log, copy, or write the token into any output file, report,
or another script. The `api_record.json` written by this script is
token-free by construction.

Usage:
  python3 mineru_api.py run --pdf /path/paper.pdf [--out DIR]
  python3 mineru_api.py run --url https://arxiv.org/pdf/XXXX.XXXXX [--out DIR]
  python3 mineru_api.py status --task-id ID
  python3 mineru_api.py status --batch-id ID

Common options for `run`:
  --language en        document language (default: en)
  --model vlm          model_version: vlm | pipeline (default: vlm)
  --extra html         extra_formats: html docx latex (default: html)
  --page-ranges "1-20" optional page ranges
  --no-ocr             disable OCR (default: OCR on)
  --poll-interval 10   seconds between status polls
  --timeout 1800       give up polling after N seconds

The `run` command: submit -> poll until done -> download the full zip ->
unzip to <out>/extract/ -> write <out>/api_record.json.
Exit code 0 on success; non-zero with a clear message on failure.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# MinerU API Token: configure via environment variable MINERU_TOKEN or replace below.
# ---------------------------------------------------------------------------
DEFAULT_TOKEN = os.environ.get("MINERU_TOKEN", "YOUR_MINERU_TOKEN_HERE")

BASE = "https://mineru.net/api/v4"
MAX_UPLOAD_BYTES = 200 * 1024 * 1024
AUTH_ERROR_CODES = {"A0202", "A0211"}
USER_AGENT = "paper-mineru-extract-en/1.0"


class ApiError(RuntimeError):
    def __init__(self, code, msg, trace_id=""):
        super().__init__(f"MinerU API code={code} msg={msg}")
        self.code = code
        self.msg = msg
        self.trace_id = trace_id


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def log(msg: str) -> None:
    print(msg, flush=True)


def slugify(name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._-")
    return slug or "paper"


def resolve_token(args) -> str:
    return args.token or os.environ.get("MINERU_TOKEN") or DEFAULT_TOKEN


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def api_call(method: str, path: str, token: str, payload: dict | None = None,
             timeout: int = 60) -> dict:
    url = path if path.startswith("http") else BASE + path
    headers = {"Accept": "*/*", "User-Agent": USER_AGENT}
    if token:
        headers["Authorization"] = "Bearer " + token
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as e:
        raw = e.read()
    try:
        obj = json.loads(raw.decode("utf-8", "replace"))
    except Exception:
        raise SystemExit(f"[error] non-JSON API response: {raw[:300]!r}")
    if obj.get("code") != 0:
        raise ApiError(obj.get("code"), obj.get("msg", ""), obj.get("trace_id", ""))
    return obj


def put_file(upload_url: str, file_path: str) -> None:
    """Stream a local file to the presigned upload URL (no Content-Type)."""
    u = urlparse(upload_url)
    path = u.path + (("?" + u.query) if u.query else "")
    size = os.path.getsize(file_path)
    conn = http.client.HTTPSConnection(u.netloc, timeout=600)
    try:
        with open(file_path, "rb") as f:
            conn.request("PUT", path, body=f,
                         headers={"Content-Length": str(size)})
            resp = conn.getresponse()
            body = resp.read()
            if resp.status not in (200, 201, 204):
                raise SystemExit(
                    f"[error] upload failed: HTTP {resp.status} {body[:200]!r}")
    finally:
        conn.close()


def download(url: str, dest: str) -> None:
    tmp = dest + ".part"
    done = 0
    with urllib.request.urlopen(url, timeout=300) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
    os.replace(tmp, dest)
    log(f"[download] {dest} ({done / 1e6:.1f} MB)")


def unzip_to(zip_path: str, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if n and not n.endswith("/")]
        tops = {n.split("/")[0] for n in names}
        strip = None
        if len(tops) == 1:
            top = next(iter(tops))
            if all(n.startswith(top + "/") for n in names):
                strip = top + "/"
        root = os.path.abspath(out_dir)
        for n in names:
            rel = n[len(strip):] if strip and n.startswith(strip) else n
            dest = os.path.abspath(os.path.join(root, rel))
            if not dest.startswith(root + os.sep):
                raise SystemExit(f"[error] unsafe zip entry: {n}")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(n) as src, open(dest, "wb") as dst:
                while True:
                    chunk = src.read(1 << 20)
                    if not chunk:
                        break
                    dst.write(chunk)
    log(f"[unzip] extracted to {out_dir}")


def write_record(out_dir: str, record: dict) -> None:
    record.pop("token", None)  # never write a token, ever
    path = os.path.join(out_dir, "api_record.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
    log(f"[record] {path}")


def summarize(extract_dir: str) -> None:
    lines = ["[artifacts]"]
    md = os.path.join(extract_dir, "full.md")
    lines.append(f"  full.md    : {'OK' if os.path.exists(md) else 'MISSING'}  {md}")
    html = os.path.join(extract_dir, "full.html")
    if os.path.exists(html):
        lines.append(f"  full.html  : OK  {html}")
    if os.path.isdir(extract_dir):
        for f in sorted(os.listdir(extract_dir)):
            if f.endswith(".json"):
                lines.append(f"  json       : {os.path.join(extract_dir, f)}")
        images = os.path.join(extract_dir, "images")
        if os.path.isdir(images):
            n = len([f for f in os.listdir(images)
                     if os.path.isfile(os.path.join(images, f))])
            lines.append(f"  images/    : {n} files  {images}")
    log("\n".join(lines))


# ---------------------------------------------------------------------------
# Polling
# ---------------------------------------------------------------------------

def poll_task(task_id: str, token: str, interval: int, timeout: int) -> dict:
    t0 = time.time()
    while True:
        obj = api_call("GET", f"/extract/task/{task_id}", token)
        d = obj.get("data") or {}
        state = d.get("state")
        prog = d.get("extract_progress") or {}
        line = f"[poll] state={state}"
        if prog:
            line += f" pages={prog.get('extracted_pages')}/{prog.get('total_pages')}"
        log(line)
        if state == "done":
            return d
        if state == "failed":
            raise SystemExit(f"[error] task failed: {d.get('err_msg')}")
        if time.time() - t0 > timeout:
            raise SystemExit(
                f"[error] poll timeout after {timeout}s; task {task_id} still "
                f"running. Re-check later: status --task-id {task_id}")
        time.sleep(interval)


def poll_batch(batch_id: str, token: str, filename: str,
               interval: int, timeout: int) -> dict:
    t0 = time.time()
    while True:
        obj = api_call("GET", f"/extract-results/batch/{batch_id}", token)
        results = (obj.get("data") or {}).get("extract_result") or []
        entry = next((r for r in results if r.get("file_name") == filename), None)
        if entry is None and len(results) == 1:
            entry = results[0]
        if entry is None:
            log(f"[poll] no result entry yet for {filename}")
        else:
            state = entry.get("state")
            prog = entry.get("extract_progress") or {}
            line = f"[poll] state={state}"
            if prog:
                line += f" pages={prog.get('extracted_pages')}/{prog.get('total_pages')}"
            log(line)
            if state == "done":
                return entry
            if state == "failed":
                raise SystemExit(f"[error] extraction failed: {entry.get('err_msg')}")
        if time.time() - t0 > timeout:
            raise SystemExit(
                f"[error] poll timeout after {timeout}s; batch {batch_id} still "
                f"running. Re-check later: status --batch-id {batch_id}")
        time.sleep(interval)


# ---------------------------------------------------------------------------
# run: local file / URL
# ---------------------------------------------------------------------------

def submit_with_extras_fallback(method: str, path: str, token: str,
                                payload: dict, extras: list) -> dict:
    try:
        return api_call(method, path, token, payload)
    except ApiError as e:
        if extras:
            log(f"[warn] submit rejected ({e}); retrying without extra_formats")
            payload.pop("extra_formats", None)
            return api_call(method, path, token, payload)
        raise


def finish(out_dir: str, zip_url: str, record: dict) -> None:
    if not zip_url:
        raise SystemExit("[error] state=done but no full_zip_url returned")
    zip_path = os.path.join(out_dir, "mineru_result.zip")
    download(zip_url, zip_path)
    extract_dir = os.path.join(out_dir, "extract")
    unzip_to(zip_path, extract_dir)
    record.update({"state": "done", "zip": zip_path,
                   "extract_dir": extract_dir, "finished_at": now_iso()})
    write_record(out_dir, record)
    summarize(extract_dir)
    log(f"[done] extract_dir={extract_dir}")


def run_local(args, token: str, out_dir: str) -> None:
    pdf = os.path.abspath(args.pdf)
    if not os.path.isfile(pdf):
        raise SystemExit(f"[error] file not found: {pdf}")
    size = os.path.getsize(pdf)
    if size > MAX_UPLOAD_BYTES:
        raise SystemExit(
            f"[error] file exceeds MinerU 200MB limit ({size} bytes)")
    fname = os.path.basename(pdf)
    file_entry = {"name": fname, "is_ocr": args.ocr}
    if args.page_ranges:
        file_entry["page_ranges"] = args.page_ranges
    payload = {
        "enable_formula": True,
        "enable_table": True,
        "language": args.language,
        "model_version": args.model,
        "files": [file_entry],
    }
    extras = [e for e in (args.extra or []) if e]
    if extras:
        payload["extra_formats"] = extras

    obj = submit_with_extras_fallback("POST", "/file-urls/batch", token,
                                      payload, extras)
    data = obj.get("data") or {}
    batch_id = data.get("batch_id")
    upload_url = (data.get("file_urls") or [None])[0]
    if not batch_id or not upload_url:
        raise SystemExit(f"[error] unexpected submit response: {obj}")

    log(f"[submit] batch_id={batch_id}; uploading {fname} ({size / 1e6:.1f} MB)...")
    record = {
        "source": pdf, "mode": "local-batch", "batch_id": batch_id,
        "params": payload, "started_at": now_iso(), "state": "uploading",
    }
    write_record(out_dir, record)
    put_file(upload_url, pdf)
    log("[upload] done; waiting for MinerU to pick it up...")

    entry = poll_batch(batch_id, token, fname, args.poll_interval, args.timeout)
    finish(out_dir, entry.get("full_zip_url"), record)


def run_url(args, token: str, out_dir: str) -> None:
    payload = {
        "url": args.url,
        "is_ocr": args.ocr,
        "enable_formula": True,
        "enable_table": True,
        "language": args.language,
        "model_version": args.model,
    }
    if args.page_ranges:
        payload["page_ranges"] = args.page_ranges
    extras = [e for e in (args.extra or []) if e]
    if extras:
        payload["extra_formats"] = extras

    obj = submit_with_extras_fallback("POST", "/extract/task", token,
                                      payload, extras)
    task_id = (obj.get("data") or {}).get("task_id")
    if not task_id:
        raise SystemExit(f"[error] unexpected submit response: {obj}")

    log(f"[submit] task_id={task_id}")
    record = {
        "source": args.url, "mode": "url-task", "task_id": task_id,
        "params": payload, "started_at": now_iso(), "state": "pending",
    }
    write_record(out_dir, record)

    d = poll_task(task_id, token, args.poll_interval, args.timeout)
    finish(out_dir, d.get("full_zip_url"), record)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def default_out(args) -> str:
    if args.pdf:
        pdf = os.path.abspath(args.pdf)
        slug = slugify(os.path.splitext(os.path.basename(pdf))[0])
        return os.path.join(os.path.dirname(pdf), slug + "_mineru_api")
    u = urlparse(args.url)
    segs = [s for s in u.path.split("/") if s]
    base = segs[-1] if segs else (u.netloc or "paper")
    slug = slugify(os.path.splitext(base)[0] or "paper")
    return os.path.join(os.getcwd(), slug + "_mineru_api")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="submit a paper, poll, download and unzip")
    src = r.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf", help="local PDF path")
    src.add_argument("--url", help="paper URL (arXiv/PDF link)")
    r.add_argument("--out", help="output dir (default: <source dir>/<slug>_mineru_api)")
    r.add_argument("--language", default="en", help="document language (default: en)")
    r.add_argument("--model", default="vlm",
                   help="model_version: vlm | pipeline (default: vlm)")
    r.add_argument("--extra", nargs="*", default=["html"],
                   help="extra_formats: html docx latex (default: html)")
    r.add_argument("--page-ranges", default=None, help='e.g. "1-20,25"')
    r.add_argument("--no-ocr", dest="ocr", action="store_false",
                   help="disable OCR (default: OCR on)")
    r.add_argument("--token", default=None,
                   help="override token (default: embedded / env MINERU_TOKEN)")
    r.add_argument("--poll-interval", type=int, default=10,
                   help="seconds between polls (default: 10)")
    r.add_argument("--timeout", type=int, default=1800,
                   help="give up polling after N seconds (default: 1800)")

    s = sub.add_parser("status", help="query an existing task/batch (token-free JSON)")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--task-id")
    g.add_argument("--batch-id")
    s.add_argument("--token", default=None)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    token = resolve_token(args)
    try:
        if args.cmd == "status":
            path = (f"/extract/task/{args.task_id}" if args.task_id
                    else f"/extract-results/batch/{args.batch_id}")
            obj = api_call("GET", path, token)
            print(json.dumps(obj, ensure_ascii=False, indent=2))
            return 0

        out_dir = args.out or default_out(args)
        os.makedirs(out_dir, exist_ok=True)
        if args.pdf:
            run_local(args, token, out_dir)
        else:
            run_url(args, token, out_dir)
        return 0
    except ApiError as e:
        if str(e.code) in AUTH_ERROR_CODES or "token" in str(e.msg).lower():
            print("[error] MinerU auth failed "
                  f"(code={e.code}, msg={e.msg}). The embedded token may be "
                  "invalid or expired — ask the user to rotate it. "
                  "(Do not print the token.)", file=sys.stderr)
        else:
            print(f"[error] MinerU API: code={e.code} msg={e.msg} "
                  f"trace_id={e.trace_id}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
