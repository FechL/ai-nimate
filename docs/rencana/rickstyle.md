# PLAN sementara: Pipeline Rickstyle, render di laptop teman

> Disusun **7 Des 2026**. Melengkapi [PLAN.md](../../PLAN.md), tidak menggantikannya.
> Label: **[V]** = dicek di repo, di komputer ini, atau di halaman resmi. **[BV]** = belum terverifikasi. **(inferensi)** = kesimpulan sendiri.

## 1. Ringkasan keputusan

| Hal | Keputusan |
|---|---|
| Mesin produksi | Repo [`rickstyle/`](../../rickstyle/): tokoh 2D di dunia 3D bergaris tinta. Dipakai sebagai pengganti Remotion selama masa sementara |
| Otomasi | **Semi-otomatis.** Claude dan skrip mengerjakan; manusia menyetujui di 3 gerbang. Dashboard lokal ada di [`dashboard/`](../../dashboard/); penjadwal dan publisher belum ada |
| Komputer kerja (Linux) | Naskah, suara, tokoh, set, ekspor, foto cek, preview, QA, mix, **membuat paket render** |
| Laptop teman (Windows) | **Hanya render frame dan gabung video.** Cukup Blender + ffmpeg |
| Perpindahan file | Satu zip lewat Google Drive atau flashdisk. Git tidak cukup: `projects/`, `.wav`, `.mp4`, `.blend` tidak ikut git [V] |
| Engine | EEVEE, 16 sample, 1080×1920, 30 fps |
| Video pertama | `trodmore` (1.973 frame, 65,8 detik): preview lolos `qa_motion.py` pada 7 Des 2026, **belum punya `mix.wav`** [V] |

## 2. Arsitektur

```mermaid
flowchart LR
    subgraph LINUX["Komputer Anda - Linux"]
        A["Naskah, suara,<br/>tokoh, set 3D"] --> B["Ekspor data<br/>frames.json + kartu"]
        B --> C["Preview + QA gerak"]
        C --> D["pack_render.py"]
    end
    subgraph KIRIM["Transfer"]
        Z["paket_judul_v1.zip"]
        H["video.mp4 + log.txt"]
    end
    subgraph WIN["Laptop teman - IdeaPad Gaming 3 15ARH7"]
        E["RENDER_PAKET.bat"] --> F["Blender 5.3 EEVEE<br/>GPU NVIDIA"]
        F --> G["ffmpeg: glow,<br/>caption, suara"]
    end
    D --> Z --> E
    G --> H
    H --> I["Cek video akhir<br/>lalu unggah"]
```

Browser (ekspor) dan Python (merakit `scene.py`) selesai di Linux, jadi laptop teman tidak perlu Node, Python, repo, atau API key.

## 3. Alur satu video

```mermaid
flowchart TD
    S1["1. Ide + riset fakta"] --> S2["2. Naskah"]
    S2 --> G1{"Gerbang 1:<br/>naskah disetujui?"}
    G1 -- "revisi" --> S2
    G1 -- "ya" --> S3["3. Suara, timing, caption"]
    S3 --> S4["4. Tokoh + story.js + set 3D"]
    S4 --> S5["5. Ekspor, foto cek, preview"]
    S5 --> Q{"qa_motion<br/>PASS?"}
    Q -- "tidak" --> S4
    Q -- "ya" --> S6["6. Mix musik + SFX"]
    S6 --> G2{"Gerbang 2:<br/>preview disetujui?"}
    G2 -- "revisi" --> S4
    G2 -- "ya" --> S7["7. Buat paket render"]
    S7 --> S8["8. Render di laptop teman"]
    S8 --> G3{"Gerbang 3:<br/>video akhir benar?"}
    G3 -- "tidak" --> S4
    G3 -- "ya" --> S9["9. Unggah manual + catat metrik"]
```

| # | Tahap | Alat | Hasil | Syarat lanjut |
|---|---|---|---|---|
| 1 | Ide, riset | Claude | `facts.md` | Tiap angka punya sumber |
| 2 | Naskah | docs/02, docs/03 | `script.txt` | **Gerbang 1** |
| 3 | Suara, timing, caption | `tts_free.py` atau `tts.py`, `tighten_voice.py`, `timing.py`, `captions.py` | wav, `captions.ass` | Tidak ada kata terpotong. ElevenLabs: sebut biaya, tunggu OK |
| 4 | Tokoh, adegan, set | `rick.js`, `story.js`, `blender/parts/` | proyek siap ekspor | Sheet tokoh disetujui |
| 5 | Ekspor, preview, QA | `export.mjs`, `preview.sh`, `qa_motion.py` | `data/`, preview | QA **PASS**, tiap shot dicek |
| 6 | Mix | ffmpeg | `mix.wav` | -14 LUFS, musik baru, lisensi dicatat |
| 7 | Paket | `pack_render.py` | zip | **Gerbang 2** |
| 8 | Render | `RENDER_PAKET.bat` | mp4 + log | Semua frame ada |
| 9 | Terbit | [checklist-upload.md](../referensi/checklist-upload.md) | posting | **Gerbang 3** |

Gerbang 2 sengaja ada **sebelum** paket dikirim, supaya waktu teman tidak terpakai untuk video yang masih akan diubah.

## 4. Serah-terima render

```mermaid
sequenceDiagram
    participant A as Anda (Linux)
    participant D as Drive / flashdisk
    participant T as Teman (Windows)

    A->>D: paket_judul_v1.zip
    A->>T: Kabari: ada paket baru
    T->>D: Unduh
    T->>T: Extract ke folder baru
    T->>T: Klik dua kali RENDER_PAKET.bat
    alt Berhasil
        T->>D: Rendered/judul.mp4 + render_log.txt
        D->>A: Cek video (Gerbang 3)
    else Terhenti (mati listrik, sleep)
        T->>T: Jalankan lagi, frame yang sudah jadi dilewati
    else Error
        T->>A: Kirim render_log.txt
        A->>D: Paket v2 yang sudah diperbaiki
    end
```

### Isi paket

```text
paket_trodmore_v1/
├── RENDER_PAKET.bat
├── render_paket.py      # dijalankan oleh Python bawaan Blender
├── paket.json           # nama, frame terakhir, sample
├── scene.py             # sudah dirakit di Linux
├── data/                # frames.json, cards/, tex/
├── mix.wav
├── captions.ass
├── fonts/LilitaOne.ttf
└── (render_log.txt muncul saat render)
```

Perkiraan ukuran sekitar 130 MB untuk `trodmore` (`data/` saja 113 MB [V]). **Jangan pernah** memasukkan `.env` ke paket.

### Perilaku `RENDER_PAKET.bat`

`.bat` hanya mencari Blender; sisanya dikerjakan `render_paket.py`. Diuji di Linux dengan Blender 5.3.0, **belum di Windows**.


- Mencari `blender.exe` seperti [`RENDER_BLENDER.bat`](../../rickstyle/blender/RENDER_BLENDER.bat), tanpa memanggil Python atau Node.
- Menulis seluruh keluaran ke `render_log.txt`, termasuk model GPU (`nvidia-smi`).
- Memeriksa **semua** frame ada dan tidak kosong sebelum ffmpeg. Skrip lama hanya memeriksa frame terakhir, dan pemeriksaannya meleset bila frame terakhir di bawah 1000 [V].
- Tidak menimpa video lama (`_v2`, `_v3`).
- Perubahan adegan = paket versi baru di folder baru, supaya frame lama tidak terpakai.

## 5. Laptop teman

**Lenovo IdeaPad Gaming 3 15ARH7** dijual dalam beberapa konfigurasi [V] ([Lenovo PSREF](https://psref.lenovo.com/syspool/Sys/PDF/IdeaPad/IdeaPad_Gaming_3_15ARH7/IdeaPad_Gaming_3_15ARH7_Spec.html)):

| Bagian | Kemungkinan |
|---|---|
| CPU | Ryzen 5 6600H / 7535HS, Ryzen 7 6800H / 7735HS |
| GPU | RTX 2050 4 GB, RTX 3050 4 GB atau 6 GB, RTX 3050 Ti 4 GB, RTX 4050 6 GB |
| RAM | DDR5, 2 slot, penawaran Lenovo sampai 16 GB |

**GPU unit teman Anda belum diketahui.** Minta teman menjalankan ini di Command Prompt dan kirim hasilnya:

```bat
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
```

### Setup sekali saja

1. Update driver NVIDIA.
2. Pasang **Blender 5.3** (sama dengan di Linux: 5.3.0 [V]).
3. Pasang ffmpeg: `winget install ffmpeg`, lalu buka ulang Command Prompt.
4. Windows Settings > System > Display > Graphics: set `blender.exe` ke **High performance**, supaya tidak memakai grafis bawaan Ryzen.
5. Saat render: colok charger, matikan sleep, tutup game, beri sirkulasi udara.
6. Sediakan ruang kosong minimal 5 GB (inferensi).

### Perkiraan waktu

| Data | Angka | Status |
|---|---|---|
| Video uji lotere di laptop Windows lama (menurut docs: RTX 4050) | 1.975 frame, 0,59 detik/frame, sekitar 19 menit render | [V] log; model GPU [BV] |
| Preview `trodmore` di Linux (skala 0,35, 8 sample) | 3,32 detik/frame, sekitar 1,8 jam | [V] |
| `trodmore` penuh di laptop teman | sekitar 20–60 menit | (inferensi), ukur di uji pertama |

Bila VRAM 4 GB tidak cukup: tutup aplikasi lain dulu. `--scale 0.75` adalah jalan terakhir karena hasilnya turun dari 1080×1920 dan harus diperbesar lagi.

## 6. Struktur folder

```text
animate/
├── PLAN.md, docs/rencana/rickstyle.md
├── dashboard/                   # web pipeline: python3 dashboard/server.py
└── rickstyle/
    ├── projects/<judul>/        # video lepas (tidak ikut git, cadangkan sendiri)
    ├── series/S##_*/            # video berseri
    ├── tools/
    │   ├── pack_render.py       # membuat zip
    │   └── paket/               # RENDER_PAKET.bat, render_paket.py (disalin ke tiap paket)
    └── blender/
```

## 7. Milestone sementara (4 minggu)

```mermaid
gantt
    title Pipeline rickstyle sementara
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Siapkan
    Cek GPU dan setup laptop teman    :a1, 2026-12-08, 3d
    pack_render dan RENDER_PAKET      :a2, 2026-12-08, 3d
    section Uji
    Uji paket pendek 5 detik          :b1, after a2, 2d
    Mix dan render penuh trodmore     :b2, after b1, 3d
    section Rutin
    Video kedua dan ketiga            :c1, 2026-12-21, 14d
    Evaluasi dan putuskan lanjutan    :milestone, m1, 2027-01-04, 0d
```

| Minggu | Selesai bila |
|---|---|
| 8–14 Des | GPU diketahui; paket 5 detik berhasil dirender teman dan kembali utuh |
| 15–20 Des | `trodmore` jadi mp4 1080×1920 dan lolos Gerbang 3 |
| 21 Des – 3 Jan | 2 video lagi; waktu kerja per tahap dicatat |
| 4 Jan 2027 | Diputuskan: tetap manual, atau bangun dashboard dan otomasi seperti PLAN.md |

## 8. Risiko

| Risiko | Mitigasi |
|---|---|
| Teman tidak selalu bisa dipakai laptopnya | Kirim paket bergiliran; sepakati hari render; preview tetap bisa di Linux |
| Versi Blender beda, error atau tampilan berubah | Kunci 5.3; uji paket pendek dulu |
| Blender memakai grafis bawaan | Setelan High performance; cek Task Manager saat uji |
| File proyek hanya ada di satu komputer | Cadangkan `projects/` ke Drive |
| Dua orang mengubah proyek | Hanya Anda yang mengubah; teman tidak mengedit isi paket |

## 9. Beda dengan PLAN.md, perlu diputuskan

| Hal | PLAN.md | Rickstyle sekarang | Usul |
|---|---|---|---|
| Durasi | 30–60 detik | 40–65 detik; `trodmore` 65,8 detik | Pendekkan ke ≤60 sebelum unggah, atau longgarkan batas |
| Bahasa | Indonesia, satu channel satu bahasa | `trodmore` berbahasa Inggris | `trodmore` jadi video uji, atau channel terpisah |
| Tema | Fauna & Flora | Cerita trik/penipuan, seri LEGO, seri Cara Kerja | Pilih satu tema untuk channel pertama |
| Musik | Tanpa musik pihak ketiga | RULEBOOK 50: musik baru tiap video | Pakai musik berlisensi jelas dan simpan buktinya, atau tanpa musik |
| Suara | TTS berlisensi komersial | `edge-tts` gratis | Cek izin komersialnya [BV] sebelum monetisasi |
| Format | Penjelasan | RULEBOOK A: cerita, bukan penjelasan | Bungkus fakta sebagai cerita |
