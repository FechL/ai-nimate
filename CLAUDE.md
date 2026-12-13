# Aturan kerja di repo animate

- Bicara dengan pemilik dalam bahasa Indonesia. Kode, nama variabel, dan pesan commit boleh bahasa Inggris.
- Jangan pernah commit kunci API, token, `.env`, atau `keys.json`. Kunci dashboard ada di `~/.config/animate-pipeline/keys.json`.
- ElevenLabs: satu take saja, sebut biaya kreditnya dulu, tunggu OK. Layanan berbayar lain (Higgsfield, Google AI Studio, Vast.ai) juga minta OK dulu.
- Render dan ekspor tidak pernah menimpa hasil sebelumnya; beri akhiran `_2`, `_v2`.
- Folder referensi (english-tracker, CG360, fechl) hanya dibaca, tidak diubah.
- `rickstyle/` adalah repo git terpisah (ai-animate-workflow, branch `alvin`) dengan `.venv` sendiri; jangan dipindah.
- Commit hanya bila diminta; push dilakukan pemilik.

## Dashboard

- Jalankan: `python3 dashboard/server.py --reload` (port 8360). Pemilik biasanya sudah menjalankannya; jangan hentikan server yang bukan Anda mulai.
- Menguji perubahan: pakai salinan data dengan `ANIMATE_ROOT=<folder salinan>` dan `PORT` lain, cek `GET /api/config` → `root` sebelum menekan tombol yang menulis.
- Server hanya memakai pustaka standar Python; frontend HTML/JS/CSS tanpa framework. Cek sintaks: `python3 -c "import ast;ast.parse(open('dashboard/server.py').read())"` dan `node --check dashboard/static/app.js`.
- Fitur yang belum jalan tidak ditampilkan di web; catat di [PLAN.md bagian 19](PLAN.md#19-pengembangan-lanjut).

## Dokumen

- Rencana dan status: `PLAN.md`. Bentuk web: `docs/rencana/rancangan-web.md`. Perbarui keduanya bila perilaku dashboard berubah.
- Riset baru disimpan di `docs/riset/reports/` dan `docs/riset/research_notes/<judul>/`.
