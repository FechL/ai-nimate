# RANCANGAN WEB — ai.nimate

> Disusun 7 Des 2026, ditulis ulang **13 Des 2026** supaya sesuai dengan web yang sudah jalan. [PLAN.md](../../PLAN.md) menjelaskan *apa* yang dikerjakan sistem; dokumen ini menjelaskan *bentuk website*-nya. Fitur yang belum dibangun tidak tampil di web dan dicatat di [PLAN.md bagian 19](../../PLAN.md#19-pengembangan-lanjut).

## Daftar isi

1. [Istilah](#1-istilah)
2. [Gambaran besar](#2-gambaran-besar)
3. [Menu](#3-menu)
4. [Pipeline](#4-pipeline)
5. [Channel](#5-channel)
6. [Halaman video](#6-halaman-video)
7. [Proses dan log](#7-proses-dan-log)
8. [Konfigurasi](#8-konfigurasi)
9. [Cara menjalankan dan menguji](#9-cara-menjalankan-dan-menguji)
10. [Keputusan terbuka](#10-keputusan-terbuka)

---

## 1. Istilah

| Istilah | Arti |
|---|---|
| **Pipeline** | Template resep video: **alur** (`alur.json`, dibaca sistem) dan **gaya** (`pip-<nama>.md`, dibaca agen AI). |
| **Workspace** | Disebut *channel* di data (`channels/<slug>/`). Satu tema dan satu bahasa, memakai **salinan** sebuah pipeline. |
| **Gerbang** | Titik henti tempat manusia wajib memutuskan. Urutannya **Naskah → Video Preview → Akhir**; gerbang berikutnya terkunci sampai gerbang sebelumnya disetujui. Video Preview hanya ada di pipeline yang membutuhkannya (Rickstyle). |
| **Proses** | Pekerjaan latar untuk satu video: naskah AI, agen Blender, QA gerak. Punya log sendiri dan bisa dibatalkan. |
| **Adapter** | Kode di `server.py` yang tahu cara membaca folder video sebuah pipeline. `default` untuk pipeline umum, `rickstyle` untuk Rickstyle. Tidak bisa diubah dari web. |

Prinsip dari PLAN.md tetap berlaku: satu channel = satu tema = satu bahasa; tidak ada produksi tanpa Gerbang Naskah; tidak ada yang terbit tanpa Gerbang Akhir.

---

## 2. Gambaran besar

```mermaid
flowchart LR
    T["Pipeline (template)<br/>alur.json + pip-nama.md"] -- "disalin saat channel dibuat" --> C["Channel<br/>salinan pipeline + pengaturan"]
    C --> V["Video<br/>folder per video"]
    V --> G1{"Gerbang Naskah"}
    G1 -- "setuju" --> P["Proses<br/>agen Blender, render GPU teman, QA"]
    P --> G2{"Gerbang Video Preview"}
    G2 -- "setuju" --> G3{"Gerbang Akhir"}
    G3 -- "setuju" --> U["Siap diunggah<br/>unggah manual"]
    G1 -- "tolak + alasan" --> E["Edit, lalu periksa lagi"]
    E --> G1
```

Setiap persetujuan terikat sidik berkas yang disetujui. Kalau naskah, preview, atau video berubah, gerbangnya kembali ke **Periksa ulang**, dan gerbang sesudahnya ikut tidak berlaku.

---

## 3. Menu

| Menu | Isi |
|---|---|
| **Dashboard** | Menunggu keputusan (semua channel), proses yang gagal, proses yang sedang berjalan, tabel channel |
| **Workspace** | Daftar workspace, + Tambah workspace (popup), halaman tiap workspace |
| **Pipeline** | Daftar template, + Tambah pipeline (popup), edit alur dan gaya |
| **Konfigurasi** | GPU teman, kunci API, tampilan |

Sidebar juga menampilkan daftar channel dengan jumlah video yang menunggu, dan kotak cari video (Ctrl K).

---

## 4. Pipeline

`pipelines/<nama>/alur.json`:

```json
{
  "nama": "rickstyle",
  "judul": "Rickstyle",
  "versi": 1,
  "deskripsi": "Kartu karakter 2D di dunia 3D Blender.",
  "adapter": "rickstyle",
  "starter": {"llm": "claude"},
  "proses": {"suara": "elevenlabs", "visual": "blender", "render_di": "laptop"},
  "pemeriksaan": {"durasi_min": 30, "durasi_max": 60, "qa_gerak": true},
  "gerbang": ["naskah", "preview", "video"]
}
```

| Bagian | Dipakai untuk |
|---|---|
| `starter.llm` | Model bawaan di popup + Naskah (AI): `claude`, `claude_cli`, `gemini` |
| `proses` | Catatan alat produksi untuk Anda dan agen; tanda "berbayar" di formulir |
| `pemeriksaan.durasi_*` | Peringatan di halaman video bila durasi di luar batas |
| `pemeriksaan.qa_gerak` | Mengaktifkan QA gerak (hanya adapter rickstyle) |
| `gerbang` | Gerbang yang dipakai; gerbang wajib adapter tidak bisa dimatikan |

Menyimpan template membuat **versi baru**; versi lama disimpan di `versi/vN/`. Channel yang memakai template itu tidak ikut berubah, hanya mendapat tanda "Versi baru".

---

## 5. Channel

```mermaid
sequenceDiagram
    participant T as Template pipeline
    participant C as Channel
    participant M as Anda
    M->>C: Buat channel dari template v3
    T->>C: Salin alur + gaya (v3)
    M->>C: Kustom gaya suara
    Note over C: Salinan berubah, template tetap v3
    M->>T: Edit template jadi v4
    T-->>C: Tanda "versi baru tersedia"
    M->>C: Lihat perbedaan, pilih perbarui atau abaikan
```

Halaman workspace punya tiga tab tetap, lalu satu tab per video yang dibuka (di kanan Pengaturan, tombol × untuk menutup; daftar tab disimpan di browser). Video tidak punya halaman sendiri: `#/video/<id>` dialihkan ke tab di workspace-nya. Tidak ada breadcrumbs.

| Tab | Isi |
|---|---|
| **Ringkasan** | Kiri: Video (5 baris per halaman). Kanan: Menunggu keputusan dan Alur workspace |
| **Pipeline** | Salinan alur dan gaya milik channel, perbedaan dengan template, tombol perbarui dari template (salinan lama diarsipkan di `arsip-pipeline/`) |
| **Pengaturan** | Nama, bahasa, tema, batas draf naskah; **Arsip video** dengan tombol Pulihkan (kembali ke path asal, dicatat di `.arsip.json`) |

`channel.json`:

| Isian | Arti |
|---|---|
| `batas_draf` | + Naskah (AI) ditolak selama sebanyak ini naskah belum diputuskan |
| `folder_video` | Folder video lama di luar `channels/` (Rickstyle ID: `rickstyle`) |

Tombol **+ Naskah** membuka popup: tulis manual, atau tulis dengan AI (judul + topik, pilih model).

---

## 6. Halaman video

| Bagian | Isi |
|---|---|
| **Preview** | Mengikuti gerbang yang sedang dikerjakan: tahap naskah hanya teks; tahap Video Preview dan Akhir menampilkan video dengan teks di kanannya. Teks punya dua tab: **Naskah** dan **Sumber fakta** (`facts.md`). |
| Edit naskah | Tombol **Edit** di tab Naskah. Naskah lama disimpan di `script_versi/`, tab menjadi *Naskah (edited)*. Kalau naskah sudah disetujui, gerbangnya kembali ke Periksa ulang dan menampilkan **Perubahan sejak disetujui**. |
| **Gerbang** | Checklist per gerbang; Setujui aktif setelah semua dicentang. **Tolak** membuka popup alasan (wajib). Gerbang yang belum boleh dibuka tampil *Terkunci*. Riwayat keputusan per gerbang ada di bawahnya. |
| **Log proses** | Satu entri per proses, terbaru di atas, dengan status Berjalan, Selesai, Gagal, Dibatalkan, atau Terputus |
| Samping | Status proses (dengan tombol **Batalkan**), Tahap produksi, QA gerak, Agen Blender, Render GPU teman |
| Kepala | **Buka folder** (pengelola berkas), **Salin path**, **Arsipkan**: folder video dipindah ke `archives/dashboard-dihapus/<channel>/`, tidak dihapus |

Gerbang Naskah juga menampilkan **perkiraan durasi baca** (2,5 kata/detik) dibanding batas pipeline, dan **naskah paling mirip** di channel yang sama (persentase frasa 3 kata yang sama; peringatan bila ≥30% atau kalimat pembuka hampir sama).

Naskah AI yang gagal menampilkan tombol **Coba lagi** dengan judul dan topik yang sama; modelnya boleh diganti.

---

## 7. Proses dan log

| Proses | Dimulai dari | Berhenti bila |
|---|---|---|
| Naskah AI | + Naskah (AI) atau Coba lagi | Naskah tersimpan, model menolak, atau dibatalkan |
| Preview otomatis | Selalu, begitu Gerbang Naskah disetujui (pipeline Blender). **Ulangi** di Gerbang Video Preview bila gagal; melewati agen bila `scene.blend` sudah ada | Agen CLI (`proses.agen`: Claude CLI, Codex CLI, atau Gemini CLI) membuat `blender/scene.blend`, GPU teman merender animasi ke `gpu_renders/*_fA-B.mp4`; batas agen 3 jam |
| QA gerak | Tombol Jalankan QA | Laporan PASS/FAIL tersimpan di `pipeline.json` |

- Satu video hanya boleh punya satu proses berjalan.
- Log ditulis ke `<video>/logs/<waktu>_<jenis>.log` baris per baris, dan halaman video memperbaruinya tiap 2 detik tanpa mengganggu pemutar video atau ketikan.
- **Batalkan** menghentikan proses beserta semua anak prosesnya (SIGINT, lalu SIGTERM 5 detik kemudian, lalu SIGKILL). Render yang sudah dikirim ke laptop teman tidak ikut batal; hentikan dari panel teman.
- Proses ikut berhenti saat server dimatikan; lognya ditandai **Terputus**. Proses yang tahan restart masuk [PLAN.md bagian 19](../../PLAN.md#19-pengembangan-lanjut).

---

## 8. Konfigurasi

| Bagian | Isi |
|---|---|
| **Render GPU teman** | Alamat layanan render di laptop teman (IPv4 Tailscale) dan kuncinya, keduanya disimpan di file kunci (bukan di kode); cek koneksi |
| **Cek sistem** | Python, folder data, ruang disk, Claude CLI, ffmpeg, blender, paket anthropic, alat Rickstyle, kunci, GPU teman: Siap / Perlu dicek / Bermasalah |
| **Kunci API** | `ANTHROPIC_API_KEY` (Claude API) dan `GEMINI_API_KEY` (Gemini). Kunci yang tersimpan menang atas environment variable bernama sama |
| **Tampilan** | Palet, font, ukuran; tersimpan di browser |

Keamanan:

- Kunci disimpan di `~/.config/animate-pipeline/keys.json` (mode 600), di luar repo, tidak pernah dikirim balik ke browser atau ditulis ke log. **Jangan pernah di-commit.**
- Dashboard hanya mendengar `127.0.0.1` dan menolak Host lain. Semua POST wajib header `X-Pipeline: 1`. Belum ada login, jadi jangan dibuka ke jaringan lain.

---

## 9. Cara menjalankan dan menguji

```bash
python3 dashboard/server.py --reload
```

Buka `http://127.0.0.1:8360`. `--reload` memulai ulang server saat `server.py` berubah; perubahan `static/` cukup Ctrl+Shift+R.

Menguji tanpa menyentuh data asli: salin `pipelines/`, `channels/`, dan beberapa folder video ke folder sementara, lalu

```bash
ANIMATE_ROOT=/tmp/uji ANIMATE_KEYS_FILE=/tmp/uji/keys.json PORT=8399 python3 dashboard/server.py
```

Cek `GET /api/config` → `root` sebelum menekan tombol yang menulis.

---

## 10. Keputusan terbuka

| # | Pertanyaan | Usulan sementara |
|---|---|---|
| 1 | Satu channel boleh memakai beberapa pipeline? | Tidak: satu pipeline per channel supaya gaya konsisten |
| 2 | Video Rickstyle lama tetap di `rickstyle/projects/` atau pindah ke `channels/rickstyle-id/videos/`? | Tetap, lewat `folder_video`, karena mesin Rickstyle dan lingkungan Python-nya memakai jalur itu |
| 3 | Dashboard dibuka dari HP? | Ya, tetapi hanya setelah login dibuat (PLAN.md bagian 19) |
| 4 | Gerbang Video Preview tetap gerbang manusia? | Ya, khusus pipeline yang merender mahal (Rickstyle) |
