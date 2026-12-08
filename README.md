# katalisa-studio-creative

Library aset visual & video **final** Katalisa. Tujuan utama: setiap file punya **link langsung** (raw) yang bisa dipakai Meta Ads (upload via URL) dan kebutuhan lain (LP Daekan, WA, Threads).

> ⚠️ **Repo ini PUBLIK.** Hanya aset final yang siap/sudah tayang, plus copy Meta final (primary text, headline, description) yang memang tampil di iklan. **Jangan** taruh naskah, prompt, brief, data pembeli, atau kunci API di sini (tempatnya di `katalisa-pmm` / project files).

## Struktur

```
assets/
  _brand/            logo, palet, font (dipakai lintas produk)
  <produk-slug>/     mis. kit-pph21-des2026, kit-hps-ppk
    video/           video iklan final (.mp4)
    image/           gambar iklan final (.png/.jpg), default 1:1
    cover/           thumbnail/cover video
    copy/            copy Meta per creative (.json): primary_text, headline, description
ASSETS.md            index tabel + link raw (otomatis)
assets.json          index mesin (dipakai Claude)
scripts/build_index.py
```

## Aturan nama file

`<kode-kreatif>-<konsep-singkat>[-<rasio>].<ext>` · huruf kecil · pakai `-` · tanpa spasi.
Contoh: `v06-bonus-minus-stickman-gelap.mp4`, `i02-checklist-hps-1x1.png`.
Kode kreatif sama dengan nama ad di Meta (`V06`, `I02`) supaya mudah dilacak.

## Cara menambah aset

1. **Web GitHub:** buka folder produk → *Add file → Upload files* → commit ke `main`.
2. **Atau minta Claude:** "simpan video X ke library" (Claude commit lewat branch + PR).
3. GitHub Action **Bangun index aset** otomatis memperbarui `ASSETS.md` & `assets.json`.

## Copy Meta per creative

Satu file JSON per creative di `assets/<produk>/copy/`, namanya sama dengan nama aset utamanya (mis. `v5-kata-senior-jangan-jadi-ppk.json`).

```json
{
  "kode": "V5",
  "nama_ad": "V5 · kata senior jangan jadi PPK",
  "produk": "Kit HPS dan Persiapan Pengadaan PPK",
  "primary_text": "≤125 karakter",
  "headline": "≤40 karakter",
  "description": "≤30 karakter",
  "cta": "LEARN_MORE",
  "link": "https://…",
  "aset": ["video/…mp4", "cover/…jpg"],
  "ai_disclosure": "OPT_IN | OPT_OUT",
  "status": "draft / live / mati",
  "tanggal": "YYYY-MM-DD"
}
```

`build_index.py` menampilkan copy ini di `ASSETS.md` (tabel "Copy Meta" per produk) dan `assets.json` (`copy`), lalu menandai copy yang kosong, melebihi batas karakter, atau memuat harga (Rp).

## Format link

```
https://raw.githubusercontent.com/vincentiuswisdaihm-sudo/katalisa-studio-creative/main/assets/<produk>/<folder>/<file>
```

Dipakai di Meta: `ads_creative_upload_media` (upload_source `URL`, media_type `VIDEO`/`IMAGE`) atau `image_url` saat membuat creative.

## Batas

| Hal | Batas |
|---|---|
| File di GitHub | ideal < 50 MB, maks keras 100 MB (kompres dulu bila lebih) |
| Meta video / gambar | 500 MB / 30 MB |
| Ukuran repo | usahakan < 1 GB; arsipkan kreatif lama yang mati |
