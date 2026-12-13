# animate

Pabrik video Shorts animasi berbahasa Indonesia. Agen AI menulis naskah dan membuat video; manusia memutuskan di tiga gerbang (**Naskah → Video Preview → Akhir**) lewat dashboard web lokal **ai.nimate**. Satu channel = satu tema = satu bahasa.

> Status **13 Des 2026**: dashboard, pipeline, channel, gerbang, agen Blender, render di GPU teman, dan QA gerak sudah jalan untuk channel **Rickstyle ID**. Unggah ke platform masih manual. Rincian dan rencana: [PLAN.md](PLAN.md) bagian 0 dan 19.

## Menjalankan dashboard

```bash
python3 dashboard/server.py --reload
```

Buka <http://127.0.0.1:8360>. Hanya Python 3 standar, tanpa paket tambahan. Kunci API diisi di halaman Konfigurasi dan disimpan di `~/.config/animate-pipeline/keys.json`, di luar repo. Cara menguji dengan data salinan: [rancangan-web.md bagian 9](docs/rencana/rancangan-web.md#9-cara-menjalankan-dan-menguji).

## Isi folder

| Folder/file | Isi |
|---|---|
| [PLAN.md](PLAN.md) | Rencana produk: status sekarang, keputusan, arsitektur, monetisasi, risiko, dan **pengembangan lanjut** (fitur yang belum dibangun) |
| [CLAUDE.md](CLAUDE.md) | Aturan kerja untuk agen AI di repo ini |
| `dashboard/` | Kode web ai.nimate: `server.py` + `static/` |
| `pipelines/<nama>/` | Template pipeline: `alur.json` (dibaca sistem) + `pip-<nama>.md` (gaya, dibaca agen) |
| `channels/<slug>/` | Channel: `channel.json`, salinan pipeline, dan videonya |
| `rickstyle/` | Mesin pipeline Rickstyle (Blender, QA, render GPU). Repo git terpisah, tidak ikut repo ini |
| `ps2/` | Prompt dan skrip finishing pipeline PS2 Sitcom |
| `docs/` | Dokumen, lihat tabel di bawah |
| `contoh/` | Contoh render dan shot untuk referensi gaya |
| `archives/` | Arsip lama dan video yang diarsipkan dari dashboard (tidak ikut git) |

## Dokumen

| Dokumen | Isi |
|---|---|
| [docs/rencana/rancangan-web.md](docs/rencana/rancangan-web.md) | Bentuk web sekarang: menu, pipeline, channel, halaman video, proses dan log, konfigurasi |
| [docs/rencana/rickstyle.md](docs/rencana/rickstyle.md) | Rencana pipeline Rickstyle: tahap, render di laptop teman, milestone |
| [docs/referensi/aturan-monetisasi.md](docs/referensi/aturan-monetisasi.md) | Aturan per platform, perubahan YouTube 2027, pajak Indonesia, regulasi AI, lisensi alat, sumber |
| [docs/referensi/checklist-upload.md](docs/referensi/checklist-upload.md) | Cek sebelum terbit, per platform |
| [docs/referensi/spec-video.md](docs/referensi/spec-video.md) | Spesifikasi master export dan safe zone |
| [docs/referensi/template-naskah.md](docs/referensi/template-naskah.md) | Template ide, naskah 30–60 detik, sumber klaim, storyboard |
| `docs/riset/` | Laporan riset (`reports/`) dan catatan per riset (`research_notes/`) |
| `docs/catatan/` | Catatan pemilik: rancangan awal, evaluasi animasi, referensi gaya |

Label di dokumen: **[V]** terverifikasi dari halaman resmi; **[BV]** belum terverifikasi; **(inferensi)** kesimpulan sendiri. Fakta platform dicek per tanggal yang tertulis di tiap dokumen; aturan platform dan pajak sering berubah, dan dokumen ini bukan nasihat hukum atau pajak.

## Tenggat dekat

| Tanggal | Apa |
|---|---|
| 31 Jan 2027 | Batas menerima syarat YPP baru [V] |
| 1 Feb 2027 | Perubahan YPP berlaku [V] |
| 10 Des (tiap tahun) | Cek info pajak AdSense / W-8BEN [V] |
