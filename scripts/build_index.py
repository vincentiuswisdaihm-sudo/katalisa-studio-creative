#!/usr/bin/env python3
"""Bangun ulang index aset: ASSETS.md (tabel siap salin) + assets.json (untuk Claude/otomasi).

Struktur yang dibaca: assets/<produk>/<video|image|cover|brand>/<file>
Copy Meta per creative: assets/<produk>/copy/<nama-aset>.json (primary_text, headline, description, ...)
Link yang dibuat: raw.githubusercontent.com (direct link, bisa dipakai Meta "upload via URL").
"""
import json, os, re, subprocess, sys, urllib.parse, hashlib
from datetime import datetime, timezone

REPO = os.environ.get("ASSET_REPO", "vincentiuswisdaihm-sudo/katalisa-studio-creative")
BRANCH = os.environ.get("ASSET_BRANCH", "main")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
EXT = {".mp4": "video", ".mov": "video", ".jpg": "image", ".jpeg": "image",
       ".png": "image", ".gif": "image", ".webp": "image"}
META_LIMIT = {"video": 500 * 1024**2, "image": 30 * 1024**2}
GIT_WARN = 50 * 1024**2


def probe(path, kind):
    """Ambil dimensi/durasi bila ffprobe tersedia (opsional)."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:format=duration", "-of", "json", path],
            capture_output=True, text=True, timeout=30).stdout
        d = json.loads(out)
        s = (d.get("streams") or [{}])[0]
        dur = d.get("format", {}).get("duration")
        r = {"width": s.get("width"), "height": s.get("height")}
        if kind == "video" and dur:
            r["duration_s"] = round(float(dur), 1)
        return r
    except Exception:
        return {}


def ratio(w, h):
    if not w or not h:
        return ""
    r = w / h
    for name, v in (("9:16", 9/16), ("4:5", 4/5), ("1:1", 1), ("16:9", 16/9)):
        if abs(r - v) < 0.02:
            return name
    return f"{w}x{h}"


def main():
    items, problems = [], []
    for dirpath, _, files in os.walk(ASSETS):
        for f in sorted(files):
            ext = os.path.splitext(f)[1].lower()
            if ext not in EXT:
                continue
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            parts = rel.split("/")
            kind = EXT[ext]
            size = os.path.getsize(full)
            with open(full, "rb") as fh:
                sha = hashlib.sha256(fh.read()).hexdigest()[:12]
            url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/" + urllib.parse.quote(rel)
            it = {"path": rel, "produk": parts[1] if len(parts) > 2 else "",
                  "folder": parts[2] if len(parts) > 3 else "", "type": kind,
                  "size_mb": round(size / 1024**2, 2), "sha256_12": sha, "raw_url": url}
            it.update(probe(full, kind))
            it["rasio"] = ratio(it.get("width"), it.get("height"))
            if " " in f or f != f.lower():
                problems.append(f"{rel}: nama file pakai huruf kecil & tanda '-' (tanpa spasi)")
            if size > META_LIMIT[kind]:
                problems.append(f"{rel}: melebihi batas Meta untuk {kind}")
            if size > GIT_WARN:
                problems.append(f"{rel}: > 50 MB, kompres dulu (batas keras GitHub 100 MB)")
            items.append(it)
    items.sort(key=lambda x: x["path"])

    copies = []
    for dirpath, _, files in os.walk(ASSETS):
        if os.path.basename(dirpath) != "copy":
            continue
        for f in sorted(files):
            if not f.endswith(".json"):
                continue
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            try:
                with open(full) as fh:
                    c = json.load(fh)
            except Exception as e:
                problems.append(f"{rel}: JSON tidak valid ({e})")
                continue
            c["path"] = rel
            c["produk_slug"] = rel.split("/")[1]
            for key, lim in (("primary_text", 125), ("headline", 40), ("description", 30)):
                v = c.get(key) or ""
                if not v:
                    problems.append(f"{rel}: {key} kosong")
                elif len(v) > lim:
                    problems.append(f"{rel}: {key} {len(v)} karakter (batas {lim})")
            if re.search(r"\brp\s?\d", " ".join(str(c.get(k, "")) for k in ("primary_text", "headline", "description")).lower()):
                problems.append(f"{rel}: ada harga (Rp) di copy")
            copies.append(c)
    copies.sort(key=lambda x: x["path"])

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with open(os.path.join(ROOT, "assets.json"), "w") as fh:
        json.dump({"repo": REPO, "branch": BRANCH, "generated": now, "assets": items,
                   "copy": copies},
                  fh, indent=2, ensure_ascii=False)

    lines = ["# Index Aset Katalisa Studio Creative", "",
             f"_Dibuat otomatis oleh `scripts/build_index.py` · {now} · {len(items)} aset. Jangan edit manual._", "",
             "Klik kanan link **raw** → salin. Link ini direct file (bukan halaman GitHub), "
             "bisa ditempel ke Meta (upload via URL) selama repo publik.", ""]
    produk = sorted({i["produk"] for i in items} | {c["produk_slug"] for c in copies})
    for p in produk:
        lines += [f"## {p}", "", "| File | Tipe | Rasio | Durasi | Ukuran | Link |",
                  "|---|---|---|---|---|---|"]
        for i in (x for x in items if x["produk"] == p):
            dur = f'{i["duration_s"]} dtk' if i.get("duration_s") else "-"
            lines.append(f'| `{i["path"].split("/", 2)[-1]}` | {i["type"]} | {i["rasio"] or "-"} | '
                         f'{dur} | {i["size_mb"]} MB | [raw]({i["raw_url"]}) |')
        lines.append("")
        pc = [c for c in copies if c["produk_slug"] == p]
        if pc:
            lines += ["### Copy Meta", "", "| Ad | Primary text | Headline | Description | Status |",
                      "|---|---|---|---|---|"]
            for c in pc:
                cell = lambda k: str(c.get(k, "") or "-").replace("|", "\\|")
                lines.append(f'| {cell("nama_ad")} | {cell("primary_text")} | {cell("headline")} | '
                             f'{cell("description")} | {cell("status")} |')
            lines.append("")
    if problems:
        lines += ["## ⚠️ Perlu dibereskan", ""] + [f"- {p}" for p in problems] + [""]
    with open(os.path.join(ROOT, "ASSETS.md"), "w") as fh:
        fh.write("\n".join(lines))
    print(f"{len(items)} aset + {len(copies)} copy diindeks, {len(problems)} catatan")
    for p in problems:
        print("  -", p)


if __name__ == "__main__":
    sys.exit(main())
