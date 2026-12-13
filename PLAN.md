# PLAN — Pabrik Shorts Animasi Otomatis

> Dicek per **29 Nov 2026**. Aturan platform sering berubah. Dokumen ini bukan nasihat hukum atau pajak.
> Label: **[V]** = terverifikasi dari halaman resmi. **[BV]** = belum terverifikasi (pihak ketiga, cuplikan pencarian, atau halaman resmi tidak terbaca). **(inferensi)** = kesimpulan kita sendiri dari fakta yang ada.
> Detail aturan dan sumber: [aturan-monetisasi.md](docs/referensi/aturan-monetisasi.md). Laporan riset: [reports/Monetisasi video AI multiplatform.md](docs/riset/reports/Monetisasi%20video%20AI%20multiplatform.md).

## Daftar isi

0. [Status sekarang](#0-status-sekarang)
1. [Ringkasan keputusan](#1-ringkasan-keputusan)
2. [Cara membaca sistem ini](#2-cara-membaca-sistem-ini)
3. [Arsitektur sistem](#3-arsitektur-sistem)
4. [Alur 8 tahap otomatis](#4-alur-8-tahap-otomatis)
5. [Dashboard web: monitoring dan verifikasi](#5-dashboard-web-monitoring-dan-verifikasi)
6. [Publikasi otomatis ke semua platform](#6-publikasi-otomatis-ke-semua-platform)
7. [Tema channel: Fauna & Flora](#7-tema-channel-fauna--flora)
8. [Banyak channel, satu tema per channel](#8-banyak-channel-satu-tema-per-channel)
9. [Durasi target 30–60 detik](#9-durasi-target-3060-detik)
10. [Tangga monetisasi](#10-tangga-monetisasi)
11. [Milestone 12 minggu](#11-milestone-12-minggu)
12. [Loop evaluasi](#12-loop-evaluasi)
13. [Teknologi](#13-teknologi)
14. [Struktur folder](#14-struktur-folder)
15. [Data](#15-data)
16. [Risiko dan mitigasi](#16-risiko-dan-mitigasi)
17. [Biaya perkiraan](#17-biaya-perkiraan)
18. [Bukti proses untuk banding](#18-bukti-proses-untuk-banding)
19. [Pengembangan lanjut](#19-pengembangan-lanjut)

---

## 0. Status sekarang

> Diperbarui **13 Des 2026**. Bagian 1–18 adalah rencana awal (29 Nov 2026) untuk channel Fauna & Flora. Bagian ini mencatat apa yang sudah benar-benar jalan dan di mana kenyataannya berbeda dari rencana. Yang belum dibangun dikumpulkan di [bagian 19](#19-pengembangan-lanjut), tidak lagi tampil di dashboard.

**Sudah jalan** (dashboard `ai.nimate`, folder `dashboard/`, rancangan di [rancangan-web.md](docs/rencana/rancangan-web.md)):

| Bagian | Isi |
|---|---|
| Pipeline (template) | `pipelines/<nama>/alur.json` + `pip-<nama>.md`. Tiga template: **Rickstyle** (Blender, render di laptop teman), **Fauna & Flora** (Remotion, belum dipakai channel), **PS2 Sitcom** (Google AI Studio + ffmpeg, belum dipakai channel). Simpan = versi baru; versi lama di `versi/`. |
| Channel | `channels/<slug>/` dengan salinan pipeline sendiri. Satu channel aktif: **Rickstyle ID** (videonya di `rickstyle/projects/` dan `rickstyle/series/`). |
| Naskah | + Naskah: tulis manual atau oleh AI (Claude API, Claude CLI, Gemini). Naskah bisa diedit di dashboard; versi lama disimpan di `script_versi/` dan naskah ditandai *(edited)*. Naskah AI yang gagal bisa dicoba lagi. |
| Gerbang manusia | Tiga gerbang berurutan: **Naskah → Video Preview → Akhir** (rencana awal: dua). Persetujuan terikat sidik berkas: kalau berkas berubah, statusnya "Periksa ulang" dan terlihat apa yang berubah sejak disetujui. Tolak wajib dengan alasan. Riwayat keputusan disimpan di `pipeline.json` per video. |
| Proses | Setelah naskah disetujui, agen CLI pilihan pipeline (Claude CLI, Codex CLI, atau Gemini CLI; Antigravity tidak punya mode baris perintah) otomatis membuat `scene.blend`, lalu GPU teman merender preview lewat Tailscale. Gerbang Video Preview baru terbuka setelah video preview ada; kalau rantai gagal ada tombol Ulangi. QA gerak (`qa_motion.py`). Semua proses punya log per jalan di `logs/` folder video, bisa **dibatalkan**, dan tampil langsung di halaman video. |
| Bantuan | Cek sistem di Konfigurasi (alat, kunci, ruang disk), perkiraan durasi baca dan naskah paling mirip di Gerbang Naskah, Arsip video dengan tombol Pulihkan, Buka folder / Salin path di halaman video, jumlah video menunggu di judul tab. |
| Data | File JSON dan teks di folder video, **bukan SQLite** (bagian 15). Kunci API di `~/.config/animate-pipeline/keys.json`, di luar repo. |

**Berbeda dari rencana:** otomasi masih dipicu manusia (tidak ada penjadwal); belum ada login, jadi dashboard hanya untuk komputer ini; terbit masih manual: video yang lolos Gerbang Akhir berstatus *Siap diunggah*.

**Fakta baru yang memengaruhi rencana** (riset 13 Des 2026, [laporan](docs/riset/reports/Riset%20pipeline%20video%20pendek%20AI.md)):

- YouTube: unggah lewat API kini 1 unit kuota per panggilan dengan bucket sendiri (100/hari), dan proyek yang belum diverifikasi tidak lagi dipaksa privat sejak 2 Nov 2026. Publisher YouTube jadi realistis untuk satu orang.
- TikTok: aplikasi yang belum diaudit hanya bisa posting privat, dan audit mengharapkan aplikasi publik. Untuk dashboard pribadi, jalur realistis adalah unggah manual atau draf/inbox.
- Monetisasi YouTube 2027 dan kebijakan *inauthentic content* (Juli 2025, diperjelas Juli 2026) menegaskan bagian 1: gerbang manusia dan cek kemiripan adalah syarat, bukan tambahan.

---

## 1. Ringkasan keputusan

| Hal | Keputusan |
|---|---|
| Tema channel pertama | **Fauna & Flora**: video penjelasan animasi tentang hewan dan tumbuhan. Contoh: "Kenapa putri malu menutup daunnya?" Detail di [bagian 7](#7-tema-channel-fauna--flora). |
| Prinsip channel | **Satu channel = satu tema = satu bahasa.** Tema lain dibuka di channel terpisah dengan sistem yang sama ([bagian 8](#8-banyak-channel-satu-tema-per-channel)). |
| Tingkat otomasi | **Otomasi penuh.** Sistem mencari ide, meriset, menulis, membuat video, memeriksa, menjadwalkan, mengunggah, dan mengumpulkan metrik sendiri. |
| Peran manusia | **Monitoring dan verifikasi lewat dashboard web**, di dua gerbang: **Gerbang 1** menyetujui topik dan naskah sebelum video dibuat (hemat token dan biaya render); **Gerbang 2** menyetujui video jadi sebelum terbit. Tidak ada video yang dibuat tanpa Gerbang 1, dan tidak ada yang terbit tanpa Gerbang 2. |
| Bahasa | Bahasa Indonesia (`bahasa: id` di konfigurasi channel). Bahasa lain = channel terpisah. |
| File | Satu master Shorts 9:16 yang identik untuk semua platform. Lihat [spec-video.md](docs/referensi/spec-video.md). |
| Platform utama | YouTube Shorts, TikTok, Instagram Reels, Facebook Reels (ke Page). |
| Platform opsional | Shopee Video, Pinterest, X. |
| Yang beda per platform | Caption/judul, hashtag, label AI, toggle konten bersponsor, tautan/keranjang produk. Semua dibuat otomatis. |
| Yang **tidak** boleh ada di video | Nama toko, ajakan khusus platform, watermark aplikasi, musik pihak ketiga. |
| Durasi | 30–60 detik ([bagian 9](#9-durasi-target-3060-detik)). |
| Frekuensi | Mulai 3–5 video per minggu per channel, maksimal 1 per hari. Bukan ratusan, walau sistem sanggup. |
| Pemasukan utama | Afiliasi (TikTok Shop, Shopee, YouTube Shopping), Gifts/Stars, endorse. Iklan hanya bonus jangka panjang. |

Kenapa afiliasi dulu, bukan iklan:

- TikTok Creator Rewards **tidak tersedia** untuk Indonesia; daftar resmi hanya 8 negara [V] ([TikTok Creator Academy](https://www.tiktok.com/creator-academy/article/eligibility)).
- Facebook Content Monetization hanya lewat undangan [V] ([Facebook for Creators](https://creators.facebook.com/tools/facebook-content-monetization)).
- Mulai 1 Feb 2027, pool iklan Shorts YouTube hanya untuk kanal dengan 10 juta views Shorts per 90 hari [V] ([YouTube Help 12504220](https://support.google.com/youtube/answer/12504220?hl=en)).
- Afiliasi TikTok Shop terbuka mulai 600 pengikut [V] ([TikTok Shop Seller Center ID](https://seller-id.tokopedia.com/university/essay?knowledge_id=6837812658128641)).

> **Peringatan penting soal otomasi penuh.** YouTube tidak melarang AI, tetapi menolak monetisasi konten yang "generik, berulang, atau diproduksi massal", dan bisa mencabut monetisasi seluruh kanal [V] ([YouTube Help 1311392](https://support.google.com/youtube/answer/1311392?hl=en)). Contoh resminya bahkan menyebut video hewan-dalam-bahaya yang berulang [V]. Otomasi penuh paling rentan di sini. Karena itu sistem ini punya empat rem: **pemeriksa kemiripan**, **batas frekuensi**, **persetujuan naskah sebelum produksi**, dan **verifikasi video sebelum terbit**.

---

## 2. Cara membaca sistem ini

Versi sebelumnya punya dua diagram ("gambaran sistem" dan "alur 8 tahap") yang tampak berbeda. Anda tidak salah tangkap: keduanya memang membingungkan karena tidak saling dirujuk. Sebenarnya keduanya menggambarkan **hal yang sama dari dua sudut**:

| Sudut pandang | Menjawab | Analogi dapur |
|---|---|---|
| **Arsitektur** ([bagian 3](#3-arsitektur-sistem)) | *Bagian apa saja* yang ada dan bagaimana mereka terhubung | Denah dapur: kompor, kulkas, meja saji |
| **Alur 8 tahap** ([bagian 4](#4-alur-8-tahap-otomatis)) | *Urutan langkah* yang dilalui satu video | Resep: potong, masak, cicipi, sajikan |

Di versi ini, **diagram arsitektur memuat 8 tahap yang sama** di dalam kotak "Pipeline", jadi keduanya langsung terlihat cocok. Tabel di [bagian 4](#4-alur-8-tahap-otomatis) menunjukkan alat mana yang dipakai di tiap tahap.

---

## 3. Arsitektur sistem

Sistem punya enam bagian. Satu video bergerak dari kiri ke kanan, berhenti dua kali di dashboard untuk disetujui, lalu metriknya kembali ke awal.

```mermaid
flowchart LR
    subgraph JADWAL["A. Penjadwal"]
        CRON["Penjadwal harian<br/>per channel"]
    end

    subgraph PIPE["B. Pipeline 8 tahap - otomatis"]
        T1["1. Ide"] --> T2["2. Riset"] --> T3["3. Naskah"]
        T4["4. Storyboard"] --> T5["5. Produksi"] --> T6["6. Pemeriksaan"] --> T7["7. Paket platform"]
    end

    subgraph DASH["C. Dashboard web"]
        G1["Gerbang 1<br/>antrian topik dan naskah"]
        Q["Gerbang 2<br/>antrian video jadi"]
        MON["Monitoring<br/>status, error, biaya, metrik"]
    end

    subgraph PUB["D. Publisher"]
        P["Unggah terjadwal<br/>via API resmi"]
    end

    subgraph PLAT["E. Platform"]
        YT["YouTube"]
        TT["TikTok"]
        IG["Instagram"]
        FB["Facebook"]
    end

    subgraph DATA["F. Data dan evaluasi"]
        DB[("SQLite + folder video")]
        T8["8. Evaluasi<br/>kumpulkan metrik"]
    end

    H(("Manusia"))

    CRON --> T1
    T3 --> G1
    H -- "baca, setujui atau edit naskah" --> G1
    G1 -- "naskah disetujui" --> T4
    G1 -- "revisi" --> T3
    T7 --> Q
    H -- "tonton, setujui atau tolak" --> Q
    H -. "pantau" .-> MON
    Q -- "disetujui" --> P
    Q -- "ditolak + alasan" --> T3
    P --> YT & TT & IG & FB
    YT & TT & IG & FB --> T8
    T8 --> DB
    PIPE <--> DB
    DB --> MON
    T8 -- "topik yang berhasil" --> T1
```

| Bagian | Tugas | Jalan di |
|---|---|---|
| A. Penjadwal | Menyalakan pipeline tiap hari sesuai kuota video per channel | Server/PC yang selalu hidup |
| B. Pipeline | Tahap 1–7: membuat satu video sampai siap unggah. Tahap 1–3 murah (teks saja); tahap 4–5 mahal (TTS, render) dan baru jalan setelah Gerbang 1 | Python + LLM API + Remotion + FFmpeg |
| C. Dashboard web | Satu-satunya tempat manusia bekerja: Gerbang 1 (naskah), Gerbang 2 (video), monitoring | Web app, bisa dibuka dari HP |
| D. Publisher | Mengunggah video yang **sudah disetujui** pada jam yang dijadwalkan | Python + API platform |
| E. Platform | Tempat video terbit | — |
| F. Data | Menyimpan semua file, keputusan, metrik; tahap 8 mengubah metrik jadi masukan ide berikutnya | SQLite + folder |

---

## 4. Alur 8 tahap otomatis

Semua tahap dikerjakan agent. Setiap tahap punya **pemeriksa otomatis**. Bila gagal, tahap diulang sampai 2 kali; bila masih gagal, video ditandai **"butuh perhatian"** di dashboard dan pipeline lanjut ke video lain.

Manusia masuk di dua titik:

| Gerbang | Kapan | Yang dicek | Kenapa di sini |
|---|---|---|---|
| **Gerbang 1: topik dan naskah** | Setelah tahap 3, sebelum storyboard | Topik layak, fakta dan sumber, alur cerita, nada persona, tidak mirip video lama | Kesalahan paling sering ada di naskah. Membetulkannya di teks jauh lebih murah daripada membuang video yang sudah dirender. |
| **Gerbang 2: video jadi** | Setelah tahap 7, sebelum terbit | Visual, suara, subtitle, label AI, toggle bersponsor, produk | Memastikan hasil produksi sesuai naskah yang disetujui |

Pipeline menyiapkan naskah **lebih banyak dari kuota**, misalnya 6–8 naskah untuk kuota 4 video per minggu, supaya Anda bisa memilih yang terbaik. Naskah yang tidak dipilih tetap di bank ide.

| # | Tahap | Dikerjakan agent | Pemeriksa otomatis | Output |
|---|---|---|---|---|
| 1 | Ide | Ambil topik dari bank ide + metrik video lama; nilai: menarik, bisa dijelaskan ≤60 detik, ada produk relevan, tidak sensitif | Tolak topik yang mirip video lama atau masuk daftar larangan ([bagian 7](#7-tema-channel-fauna--flora)) | `01_ide.md` |
| 2 | Riset | Cari sumber, catat asal setiap klaim | Setiap klaim punya ≥1 sumber tepercaya; klaim angka butuh 2 sumber | `02_riset.md` |
| 3 | Naskah | Tulis naskah dengan sudut pandang khas channel (persona, gaya humor, pembuka) | Pemeriksa fakta (LLM kedua membandingkan naskah dengan riset), cek kata terlarang, cek kemiripan dengan naskah lama | `03_naskah.md` |
| — | **Gerbang 1 (manusia)** | Naskah + ringkasan topik + tabel sumber masuk antrian dashboard | Manusia **Setujui / Edit langsung / Minta revisi / Buang** | `approval_naskah.json` |
| 4 | Storyboard | Pecah naskah per adegan, pilih komponen animasi dan variasi tata letak | Variasi: urutan dan jenis adegan tidak sama dengan 5 video terakhir | `04_storyboard.json` |
| 5 | Produksi | TTS, animasi Remotion, subtitle Whisper, gabung FFmpeg | Durasi audio cocok dengan naskah; subtitle cocok dengan naskah | `05_audio/`, `05_subtitle.srt`, `render/master.mp4` |
| 6 | Pemeriksaan | Cek teknis dan kebijakan (tabel di bawah) | Wajib lolos semua | `06_qc.json` |
| 7 | Paket platform | Caption, hashtag, judul, sampul, label AI, toggle bersponsor, produk afiliasi per platform; usulan jam terbit | Satu e-commerce per postingan; panjang caption sesuai batas | `07_paket/` |
| — | **Gerbang 2 (manusia)** | Video masuk antrian dashboard | Manusia **Setujui / Tolak / Minta revisi** | `approval_video.json` |
| 8 | Evaluasi | Setelah terbit: tarik metrik 1, 3, 7, 28 hari; rangkum; perbarui skor bank ide | — | `08_evaluasi.md`, tabel `metrics` |

```mermaid
flowchart TD
    S1["1. Ide"] --> C1{"Lolos cek ide?"}
    C1 -- "tidak" --> S1
    C1 -- "ya" --> S2["2. Riset"]
    S2 --> C2{"Semua klaim bersumber?"}
    C2 -- "tidak" --> S2
    C2 -- "ya" --> S3["3. Naskah"]
    S3 --> C3{"Lolos cek fakta dan kemiripan?"}
    C3 -- "tidak" --> S3
    C3 -- "ya" --> G1{"Gerbang 1: manusia cek topik dan naskah"}
    G1 -- "buang" --> BANK["Kembali ke bank ide"]
    G1 -- "minta revisi" --> S3
    G1 -- "setujui atau edit" --> S4["4. Storyboard"]
    S4 --> C4{"Cukup bervariasi?"}
    C4 -- "tidak" --> S4
    C4 -- "ya" --> S5["5. Produksi"]
    S5 --> S6["6. Pemeriksaan teknis dan kebijakan"]
    S6 --> C6{"Lolos semua cek?"}
    C6 -- "tidak" --> S5
    C6 -- "ya" --> S7["7. Paket per platform"]
    S7 --> V{"Gerbang 2: manusia cek video jadi"}
    V -- "tolak" --> X["Arsip + alasan<br/>jadi pelajaran agent"]
    V -- "minta revisi" --> S5
    V -- "setujui" --> PUB["Publisher unggah sesuai jadwal"]
    PUB --> S8["8. Evaluasi metrik"]
    S8 --> S1

    C1 -. "gagal 3 kali" .-> ATT["Tandai butuh perhatian di dashboard"]
    C3 -. "gagal 3 kali" .-> ATT
    C6 -. "gagal 3 kali" .-> ATT
```

### Pemeriksaan otomatis (tahap 6)

| Cek | Aturan | Dasar |
|---|---|---|
| Durasi | 30–60 detik | [Bagian 9](#9-durasi-target-3060-detik) |
| Format | MP4, H.264 + AAC 48 kHz, 1080×1920, 30 fps konstan | [spec-video.md](docs/referensi/spec-video.md) |
| Safe zone | Teks penting di pita tengah | [spec-video.md](docs/referensi/spec-video.md) |
| Teks | Subtitle sesuai naskah; tidak ada nama toko atau ajakan khusus platform | Klausul 7.2(e) Shopee [V] ([Shopee Help 71217](https://help.shopee.co.id/portal/article/71217)) |
| Aset | Setiap aset (SFX, font, gambar) punya catatan lisensi; tidak ada musik pihak ketiga | [aturan-monetisasi.md#musik](docs/referensi/aturan-monetisasi.md#musik) |
| Watermark | Tidak ada logo aplikasi lain | TikTok menganggap watermark lain tidak orisinal [BV] |
| Kemiripan | Bandingkan naskah, judul, dan urutan adegan dengan semua video lama di channel | YouTube melarang konten bertemplat atau berulang [V] ([1311392](https://support.google.com/youtube/answer/1311392?hl=en)) |
| Konten mengganggu | Tidak ada adegan hewan terluka, mati, disiksa, atau dalam bahaya sebagai daya tarik | YouTube: konten yang mengganggu, termasuk hewan-dalam-bahaya berulang, tidak bisa dimonetisasi [V] ([1311392](https://support.google.com/youtube/answer/1311392?hl=en)) |
| Topik sensitif | Tandai klaim kesehatan (tanaman obat, obat hewan), hukum, keuangan | Persona AI sebagai pakar di topik ini tidak bisa dimonetisasi [V] ([1311392](https://support.google.com/youtube/answer/1311392?hl=en)) |
| Produk | Visual produk tidak mengubah fitur, ukuran, warna dari listing | Pedoman AI Shopee Video (halaman SG) [V] |

Ambang angka untuk "terlalu mirip" belum ada di riset. Mulai dengan ambang ketat, lalu sesuaikan dari keputusan tolak/setujui di dashboard (inferensi).

---

## 5. Dashboard web: monitoring dan verifikasi

Dashboard adalah **satu-satunya tempat kerja manusia**. Bisa dibuka dari HP, wajib login.

> **Status 13 Des 2026:** yang sudah ada adalah Dashboard, Channel (Ringkasan, Pipeline, Pengaturan), Pipeline, Konfigurasi, dan halaman video dengan tiga gerbang. Kalender, Metrik, Afiliasi, Biaya, dan login masuk [bagian 19](#19-pengembangan-lanjut). Bentuk halaman yang sekarang: [rancangan-web.md](docs/rencana/rancangan-web.md).

### Halaman

| Halaman | Isi | Tindakan manusia |
|---|---|---|
| Ringkasan | Status pipeline tiap channel, isi kedua antrian, terbit minggu ini, peringatan aktif | Pantau |
| **Gerbang 1: antrian naskah** | Daftar topik + naskah yang menunggu, dengan sisa kuota minggu ini | Buka dan putuskan |
| Detail naskah | Judul kerja, pilar, alasan topik dipilih, naskah lengkap dengan perkiraan durasi, tabel sumber (klaim angka ditandai), hasil cek fakta, skor kemiripan + naskah lama terdekat, usulan produk afiliasi | **Setujui**, **Edit langsung** lalu setujui, **Minta revisi** (catatan), **Buang** (alasan) |
| **Gerbang 2: antrian video** | Daftar video siap terbit, diurutkan menurut jadwal | Buka dan putuskan |
| Detail video | Pemutar video, naskah yang disetujui, hasil cek otomatis, paket caption per platform, label AI dan toggle bersponsor, produk afiliasi, jadwal terbit | **Setujui**, **Tolak** (wajib alasan), **Minta revisi** (catatan), edit caption |
| Kalender | Jadwal terbit per platform | Geser jadwal |
| Metrik | Views, retensi, pengikut per platform dan topik | Pantau |
| Afiliasi | Klik, pesanan, komisi per produk/program | Pantau |
| Biaya | Pemakaian LLM API, TTS, server per bulan | Pantau, set batas |
| Peringatan dan log | Error, unggahan gagal, peringatan platform, klaim hak cipta | Tanggapi |
| Pengaturan channel | Tema, persona, bahasa, kuota per minggu, jam terbit, daftar larangan | Ubah |

### Checklist Gerbang 1 (naskah)

Tombol **Setujui** baru aktif setelah semua dicentang:

- [ ] Topik menarik dan cocok dengan tema channel.
- [ ] Fakta utama benar; klaim angka punya sumber tepercaya.
- [ ] Alur jelas: pembuka memancing rasa ingin tahu, penjelasan bisa dipahami dalam ≤60 detik.
- [ ] Nada sesuai persona channel.
- [ ] Tidak mirip video lama.
- [ ] Tidak masuk daftar larangan (hewan menderita, klaim obat, satwa dilindungi, konten anak).

Bila Anda mengedit naskah langsung, versi Anda yang dipakai dan perubahannya disimpan sebagai pelajaran untuk agent.

### Checklist Gerbang 2 (video)

Tombol **Setujui** baru aktif setelah semua dicentang:

- [ ] Sudah menonton video sampai habis.
- [ ] Isi video sesuai naskah yang disetujui; visual tidak salah menggambarkan hewan/tumbuhan.
- [ ] Tidak ada adegan hewan menderita atau menakutkan sebagai daya tarik.
- [ ] Suara dan subtitle jelas.
- [ ] Label AI dan toggle bersponsor sudah benar per platform.
- [ ] Produk afiliasi relevan dan hanya satu e-commerce per postingan.

Detail per platform: [checklist-upload.md](docs/referensi/checklist-upload.md).

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant D as Dashboard
    participant M as Manusia
    participant U as Publisher
    participant S as Platform

    Note over P,M: Gerbang 1 - murah, hanya teks
    P->>D: Topik + naskah + sumber + skor kemiripan
    D->>M: Notifikasi "naskah menunggu"
    alt Setujui atau edit
        M->>D: Setujui, boleh setelah mengedit
        D->>P: Lanjut storyboard dan produksi
    else Minta revisi
        M->>D: Catatan revisi
        D->>P: Tulis ulang naskah
    else Buang
        M->>D: Alasan
        D->>P: Topik kembali ke bank ide
    end

    Note over P,M: Gerbang 2 - setelah video dirender
    P->>D: Video + paket platform
    D->>M: Notifikasi "video menunggu"
    alt Setujui
        M->>D: Setujui
        D->>U: Masukkan ke jadwal terbit
        U->>S: Unggah pada jam terjadwal
        S-->>U: URL dan status
        U-->>D: Tampilkan berhasil atau gagal
    else Minta revisi
        M->>D: Catatan revisi
        D->>P: Ulang dari tahap produksi
    else Tolak
        M->>D: Alasan penolakan
        D->>P: Simpan alasan sebagai aturan baru
    end
```

### Kenapa dua gerbang menghemat biaya

| Tahap | Biaya relatif | Dampak bila naskah ternyata salah |
|---|---|---|
| 1–3 Ide, riset, naskah | Rendah: hanya token teks | Ditolak di Gerbang 1, tidak ada biaya lanjutan |
| 4–5 Storyboard, TTS, render | Tinggi: token, karakter TTS, waktu CPU | Dengan Gerbang 1, biaya ini hanya keluar untuk naskah yang sudah Anda setujui |
| 6–7 Pemeriksaan, paket | Rendah | — |

Angka biaya per tahap belum diukur. Halaman Biaya di dashboard mencatatnya per video supaya penghematan terlihat (inferensi).

### Rem otomatis

Sistem **menghentikan publikasi sendiri** dan mengirim peringatan bila:

| Pemicu | Tindakan |
|---|---|
| Ada peringatan/pelanggaran dari platform (strike, video dihapus, monetisasi ditinjau) | Hentikan publikasi channel itu sampai manusia membuka kembali |
| Klaim hak cipta pada video | Hentikan publikasi; tandai aset yang dicurigai |
| Unggahan gagal 3 kali berturut-turut | Hentikan publisher platform itu |
| Biaya bulan berjalan melewati batas | Hentikan pipeline (publisher tetap jalan untuk video yang sudah disetujui) |
| Antrian Gerbang 1 kosong | Tidak ada video yang diproduksi. Sistem **tidak pernah** merender naskah yang belum disetujui. |
| Antrian Gerbang 2 kosong | Tidak ada yang terbit. Sistem **tidak pernah** menerbitkan video tanpa persetujuan. |

Video yang disetujui tetap bisa dibatalkan di kalender sebelum jamnya tiba.

---

## 6. Publikasi otomatis ke semua platform

Tidak ada platform yang secara eksplisit melarang mengunggah file yang sama ke platform lain. Aturannya membidik konten orang lain, konten tanpa transformasi, dan watermark platform lain. Jadi: unggah master bersih secara native sebagai pemilik karya (inferensi dari riset; lihat [aturan-monetisasi.md](docs/referensi/aturan-monetisasi.md#originalitas-dan-crosspost)).

```mermaid
flowchart LR
    M["master.mp4 yang disetujui"] --> PUB["Publisher"]

    PUB --> YT["YouTube Shorts<br/>Data API"]
    PUB --> IG["Instagram Reels<br/>Content Publishing API"]
    PUB --> FB["Facebook Reels<br/>Page API"]
    PUB --> TT{"TikTok<br/>API sudah diaudit?"}
    TT -- "ya" --> TTA["Direct Post API<br/>is_aigc + toggle brand"]
    TT -- "belum" --> TTB["Jalur sementara:<br/>Buffer atau notifikasi ke HP"]
    PUB -.-> OPT["Opsional: Shopee Video,<br/>Pinterest, X"]
```

| Platform | Jalur otomatis | Batas | Label AI / bersponsor lewat API | Status |
|---|---|---|---|---|
| YouTube | Data API `videos.insert` + `status.publishAt` | 100 unggahan/hari; proyek belum diverifikasi tidak lagi dipaksa privat | Dicentang manual di Studio bila perlu (animasi AI dikecualikan dari label) | [V] ([videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert)) |
| Instagram | Content Publishing API, `media_type=REELS` | 100 post/24 jam (dokumen juga menyebut 50); file harus di URL publik; akun profesional | Label "Paid partnership" hanya di aplikasi [BV] | [V] ([Meta Developers](https://developers.facebook.com/docs/instagram-platform/content-publishing)) |
| Facebook | `POST /{page_id}/video_reels` | 30 Reels/24 jam; jadwal 10 menit–29 hari; hanya Page; 3–90 detik | Flag `is_ai_generated` | [V] ([Meta Developers](https://developers.facebook.com/docs/video-api/guides/reels-publishing)) |
| TikTok | Content Posting API (Direct Post) | **Klien belum diaudit hanya bisa posting privat** | `is_aigc` dan toggle konten brand | [V] ([TikTok Developers](https://developers.tiktok.com/doc/content-posting-api-get-started)) |
| TikTok (sementara) | Buffer: mendukung profil bisnis TikTok | Free 3 channel, 10 antrean/channel | Tidak jelas apakah label AI bisa diatur | [V] harga; kontrol label [BV] ([Buffer](https://buffer.com/pricing)) |

Catatan TikTok:
- Selama audit API belum lolos, ada dua pilihan: (a) Buffer, yang butuh akun bisnis TikTok; (b) publisher mengirim notifikasi ke HP berisi file dan caption, lalu manusia mengunggah sendiri di aplikasi (±1 menit).
- Dampak akun bisnis terhadap afiliasi TikTok Shop belum terverifikasi [BV]. Creator Rewards hanya untuk akun pribadi [V], tetapi program itu memang tidak tersedia di Indonesia. Cek sebelum memilih (a).
- ~~Ajukan audit TikTok sejak awal.~~ Dicabut 13 Des 2026: TikTok tidak menerima klien untuk pemakaian pribadi, jadi audit tidak realistis untuk dashboard lokal. Pakai unggah manual atau draf/inbox.

Kebijakan praktis yang dijalankan publisher:
- **Label AI di TikTok, Meta, dan Shopee Video: selalu nyala.** Di YouTube, animasi AI dikecualikan [V]; pakai label bila ada adegan realistis.
- **Satu e-commerce per postingan.** Postingan bertautan Shopee tidak boleh juga menautkan e-commerce lain [V] ([Shopee Help 71217](https://help.shopee.co.id/portal/article/71217)).
- **Jeda antar-platform dan antar-video.** Jangan unggah banyak video mirip secara beruntun (pelajaran dari kasus ALS Cyborg [BV]).

---

## 7. Tema channel: Fauna & Flora

### Pilar konten

Variasi pilar mencegah video terasa bertemplat (inferensi).

| Pilar | Contoh judul | Produk afiliasi yang relevan |
|---|---|---|
| Perilaku hewan peliharaan | "Kenapa kucing suka masuk kardus?" | Mainan, makanan, pasir kucing |
| Keajaiban hewan liar | "Gurita bisa berubah warna dalam sekejap. Caranya?" | Buku, mainan edukasi |
| Tumbuhan unik | "Kenapa putri malu menutup daunnya?" | Bibit, pot, media tanam |
| Berkebun dan tanaman rumah | "Kenapa ujung daun monstera menguning?" | Pupuk, alat siram, pot |
| Hewan dan tumbuhan Indonesia | "Rafflesia: bunga raksasa tanpa daun" | Buku, peta, kaos tema (opsional) |
| Mitos vs fakta | "Benarkah ikan mas cuma ingat 3 detik?" | Akuarium, pakan ikan |

### Sumber fakta yang diutamakan agent

Situs lembaga ilmiah dan basis data spesies (misalnya IUCN Red List, GBIF, Kew Plants of the World Online, BRIN), jurnal ilmiah, dan situs museum/kebun raya. Blog dan video lain tidak boleh jadi sumber tunggal (inferensi; daftar ini belum diriset).

### Larangan untuk tema ini

| Larangan | Alasan | Status |
|---|---|---|
| Hewan terluka, disiksa, mati, atau dalam bahaya sebagai daya tarik | YouTube: konten mengganggu dan hewan-dalam-bahaya berulang tidak bisa dimonetisasi | [V] ([1311392](https://support.google.com/youtube/answer/1311392?hl=en)) |
| Gaya yang ditujukan untuk anak-anak | Kanal *made for kids* dikecualikan dari YouTube Shopping; akun yang fokus pada konten anak tidak memenuhi syarat Instagram Gifts | [V] ([13376398](https://support.google.com/youtube/answer/13376398?hl=en); [Instagram Help](https://help.instagram.com/738469380549477)) |
| Klaim khasiat tanaman obat atau saran pengobatan hewan | Topik kesehatan termasuk sensitif untuk persona AI | [V] ([1311392](https://support.google.com/youtube/answer/1311392?hl=en)) |
| Promosi jual-beli satwa/tumbuhan dilindungi atau hewan hidup | Kemungkinan melanggar hukum konservasi dan aturan marketplace | [BV], belum diriset |
| Adegan hewan "realistis" buatan AI tanpa label | Wajib label di beberapa platform | [V]/[BV], lihat [aturan-monetisasi.md](docs/referensi/aturan-monetisasi.md) |

Soal *made for kids*: status ini wajib diisi jujur di YouTube. Jadi konten harus memang dirancang untuk penonton umum/remaja-dewasa (bahasa, humor, kedalaman fakta), bukan sekadar mengisi "tidak" (inferensi). Gaya animasi lucu tetap boleh; yang penting sasaran penontonnya.

---

## 8. Banyak channel, satu tema per channel

Satu sistem melayani banyak channel. Setiap channel punya konfigurasi, akun, dan bank ide sendiri.

```mermaid
flowchart TD
    SYS["Satu sistem<br/>pipeline + dashboard + publisher"]
    SYS --> C1["Channel 1: Fauna & Flora<br/>bahasa id - aktif"]
    SYS -.-> C2["Channel 2: tema lain<br/>dibuka setelah channel 1 terbukti"]
    SYS -.-> C3["Channel 3: Fauna & Flora versi Inggris<br/>bahasa en - nanti"]
    C1 --> A1["Akun sendiri di tiap platform<br/>persona, gaya, bank ide sendiri"]
```

Contoh `channels/fauna-flora/config.yaml`:

```yaml
nama: "Fauna & Flora"
bahasa: id
tema: "Penjelasan animasi tentang hewan dan tumbuhan"
penonton: "umum, remaja dan dewasa"   # bukan made for kids
persona: "Narator penasaran yang suka fakta aneh"
pilar: [peliharaan, hewan_liar, tumbuhan_unik, berkebun, indonesia, mitos_fakta]
larangan: [hewan_menderita, klaim_obat, jual_satwa_dilindungi, konten_anak]
akun:
  youtube: "@..."
  tiktok: "@..."
  instagram: "@..."
  facebook_page_id: "..."
kuota_per_minggu: 4
maks_per_hari: 1
jam_terbit: ["18:00", "19:30"]
tts:
  provider: elevenlabs
  voice: "..."
durasi_detik: {min: 30, max: 60}
batas_biaya_bulanan_idr: 500000
```

Aturan membuka channel baru:
- Buka setelah channel pertama lolos evaluasi ([bagian 12](#12-loop-evaluasi)), supaya masalah tidak berlipat ganda (inferensi).
- Setiap channel harus benar-benar beda tema dan konten. YouTube bisa mematikan monetisasi atau menghapus semua kanal milik orang yang sama, dan membuat kanal baru untuk menghindari pembatasan bisa berujung penghapusan semua kanal [V] ([YouTube Help 1311392](https://support.google.com/youtube/answer/1311392?hl=en)).

---

## 9. Durasi target 30–60 detik

| Pertimbangan | Fakta | Status |
|---|---|---|
| YouTube: Shorts >1 menit dengan klaim hak cipta | Diblokir global, tidak bisa dimonetisasi | [V] ([YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en)) |
| YouTube: batas Shorts | Sampai 3 menit | [V] |
| Facebook Reels via API | 3–90 detik | [V] ([Meta Developers](https://developers.facebook.com/docs/video-api/guides/reels-publishing)) |
| Instagram | Reels ≤3 menit direkomendasikan ke non-pengikut | [BV] |
| TikTok Creator Rewards | Butuh ≥1 menit, tapi program tidak tersedia di Indonesia | Durasi [BV]; ketersediaan [V] |

Batas atas 60 detik menghindari blokir YouTube dan tetap dalam batas API Facebook. Format penjelasan butuh minimal ±30 detik untuk pembuka, isi, dan penutup (inferensi).

---

## 10. Tangga monetisasi

Urutan berdasarkan ambang terendah. Cek ulang sebelum mendaftar.

| Anak tangga | Syarat utama | Yang didapat | Status |
|---|---|---|---|
| 0. Identitas & pajak | KTP, NPWP/NIK, rekening atas nama sendiri | Syarat dasar hampir semua program | [aturan-monetisasi.md](docs/referensi/aturan-monetisasi.md#pajak-dan-identitas-indonesia) |
| 1. Shopee Affiliate | Individu, KTP dan/atau NPWP sebelum komisi dibayar | Komisi mingguan | [V] ([Shopee Help 71217](https://help.shopee.co.id/portal/article/71217)) |
| 1b. Pinterest + Shopee | Akun Shopee Affiliate tertaut | Komisi Shopee dari Pin/video | Peluncuran [V]; syarat [BV] |
| 2. TikTok Shop Affiliate | **600 pengikut**, 18+, unggah dalam 28 hari terakhir, verifikasi identitas & info pajak | Keranjang di video; di bawah 600 hanya "Link-Share Only" | [V] ([Seller Center ID](https://seller-id.tokopedia.com/university/essay?knowledge_id=6837812658128641)) |
| 3. Instagram Gifts | **500 pengikut**, 18+, akun profesional, bukan akun fokus anak | US$0,01 per Star | [V] ([Instagram Help](https://help.instagram.com/738469380549477)) |
| 3b. Facebook Stars | 500 pengikut selama 30 hari | Stars | Indonesia belum dikonfirmasi [BV] |
| 4. YouTube YPP tier 500 | **500 subs** + 3 unggahan/90 hari + 3 juta views Shorts/90 hari (atau 3.000 jam/365 hari) | YouTube Shopping (bukan kanal *made for kids*), membership, Super Thanks | [V] ([13429240](https://support.google.com/youtube/answer/13429240?hl=en)) |
| 5. Brand deal | TikTok One ~10.000 pengikut [BV]; IG Creator Marketplace 1.000 pengikut [BV] | Endorse, misalnya brand makanan hewan atau perlengkapan kebun | [BV] |
| 5b. Shopee Video Creator | 18+, 10.000 pengikut, anggota Shopee Affiliate | Imbalan tiap 14 hari | [V] (halaman Jan 2024) |
| 6. Bagi hasil iklan / undangan | YouTube (mulai 1 Feb 2027): 1.000 subs + 20 juta views Shorts/90 hari; pool butuh 10 juta/90 hari. Facebook: undangan. | Iklan | [V] |

```mermaid
flowchart BT
    A["0. KTP, NPWP/NIK, rekening"] --> B["1. Shopee Affiliate"]
    B --> C["2. TikTok Shop Affiliate<br/>600 pengikut"]
    C --> D["3. Instagram Gifts<br/>500 pengikut"]
    D --> E["4. YouTube tier 500<br/>500 subs + 3 jt views Shorts per 90 hari"]
    E --> F["5. Brand deal<br/>makanan hewan, perlengkapan kebun"]
    F --> G["6. Bagi hasil iklan<br/>YouTube 20 jt views per 90 hari mulai 2027"]
```

---

## 11. Milestone 12 minggu

Mulai Selasa 1 Des 2026. Urutan dibangun agar **video pertama bisa terbit secepatnya**, lalu otomasi ditambah lapis demi lapis.

| Minggu | Tanggal (perkiraan) | Target | Selesai bila |
|---|---|---|---|
| 1 | 1–7 Des 2026 | Kerangka pipeline: tahap 1–5 jalan dari satu perintah untuk channel Fauna & Flora | Satu perintah menghasilkan `master.mp4` dari topik |
| 2 | 8–14 Des 2026 | Tahap 6 (pemeriksaan) dan 7 (paket platform); bank ide 50 topik | Video gagal cek tidak bisa lanjut; paket caption 4 platform terbuat |
| 3 | 15–21 Des 2026 | Dashboard versi 1: login, Gerbang 1 (antrian naskah, edit naskah) dan Gerbang 2 (antrian video), tombol setujui/tolak/revisi | Satu naskah dan satu video disetujui lewat HP; produksi tidak jalan tanpa Gerbang 1 |
| 4 | 22–28 Des 2026 | Publisher YouTube, Instagram, Facebook; TikTok unggah manual | Video yang disetujui terbit otomatis di 3 platform |
| 5–8 | 29 Des 2026 – 25 Jan 2027 | Jalan rutin 3–5 video/minggu; penjadwal harian; rem otomatis; halaman biaya dan log | 12–20 video terbit; tidak ada video terbit tanpa persetujuan |
| 9–12 | 26 Jan – 22 Feb 2027 | Tahap 8: tarik metrik otomatis; halaman metrik dan afiliasi; skor bank ide dari metrik | Laporan mingguan otomatis di dashboard |
| Akhir | ~22 Feb 2027 | Evaluasi setelah ~30 video | Keputusan lanjut, ubah, atau buka channel kedua ([bagian 12](#12-loop-evaluasi)) |

Tenggat penting:

| Tanggal | Apa | Status |
|---|---|---|
| **10 Des** (tiap tahun) | Cek info pajak AdSense dan klaim treaty (W-8BEN, NPWP sebagai TIN); tanpa info pajak Google bisa memotong hingga 24% | [V] ([10390801](https://support.google.com/youtube/answer/10390801?hl=en)) |
| **31 Jan 2027** | Batas menerima syarat YPP baru (khusus anggota YPP) | [V] ([72851](https://support.google.com/youtube/answer/72851?hl=en)) |
| **1 Feb 2027** | Perubahan YPP berlaku | [V] ([12843009](https://support.google.com/youtube/answer/12843009)) |

Channel baru belum punya AdSense atau YPP pada tanggal-tanggal ini. Tetap dicatat karena berulang dan berlaku begitu channel memenuhi syarat (inferensi).

```mermaid
gantt
    title Milestone 12 minggu mulai Desember 2026
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Membangun
    Pipeline tahap 1-5             :b1, 2026-12-01, 7d
    Pemeriksaan dan paket platform :b2, after b1, 7d
    Dashboard verifikasi           :b3, after b2, 7d
    Publisher otomatis             :b4, after b3, 7d
    section Menjalankan
    Rutin 3-5 video per minggu     :r1, after b4, 28d
    Metrik otomatis dan laporan    :r2, after r1, 28d
    section Tenggat
    Cek info pajak AdSense         :milestone, t1, 2026-12-10, 0d
    Batas terima syarat YPP        :milestone, t2, 2027-01-31, 0d
    Perubahan YPP berlaku          :milestone, t3, 2027-02-01, 0d
    Evaluasi sekitar 30 video      :milestone, t4, 2027-02-22, 0d
```

---

## 12. Loop evaluasi

Agent menyiapkan laporan dan **usulan** perubahan. Manusia menyetujui usulan itu di dashboard, sama seperti menyetujui video.

| Pertanyaan | Data dari |
|---|---|
| Views dan retensi membaik? | Tabel `metrics` |
| Pilar/topik mana yang menang? | `metrics` per `videos.pilar` |
| Ada komentar yang bertanya? | Rangkuman komentar oleh agent |
| Ada klik/penjualan afiliasi? | Tabel `affiliate` |
| Berapa naskah dan video ditolak di tiap gerbang, dan kenapa? | Tabel `approvals` (kolom `gerbang`) |
| Biaya per video sanggup? | Tabel `costs` |

```mermaid
flowchart TD
    A["Terbit sekitar 30 video"] --> B["Agent rangkum metrik dan alasan penolakan"]
    B --> Q1{"Views dan retensi membaik?"}
    Q1 -- "tidak" --> F1["Usulan: ubah pilar, judul, atau 3 detik pembuka"]
    Q1 -- "ya" --> Q2{"Ada klik atau penjualan afiliasi?"}
    Q2 -- "tidak" --> F2["Usulan: ganti produk dan caption"]
    Q2 -- "ya" --> Q3{"Tingkat penolakan rendah?"}
    Q3 -- "tidak" --> F3["Usulan: perketat pemeriksa otomatis"]
    Q3 -- "ya" --> GO["Lanjut: naikkan kuota pelan-pelan"]
    F1 --> APP{"Manusia setujui usulan?"}
    F2 --> APP
    F3 --> APP
    APP -- "ya" --> NEXT["10 video berikutnya"]
    APP -- "tidak" --> NEXT
    GO --> NEXT
    NEXT --> B
    GO --> L{"Terbukti 3-6 bulan?"}
    L -- "ya" --> NEW["Buka channel kedua: tema lain atau bahasa lain"]
    L -- "belum" --> NEXT
```

Aturan: **jika jawabannya kebanyakan "tidak", ubah isi dulu sebelum menaikkan kuota.**

---

## 13. Teknologi

| Komponen | Pilihan | Catatan lisensi/batas | Status |
|---|---|---|---|
| Pengatur alur dan penjadwal | Python + penjadwal (cron atau APScheduler) | — | — |
| Naskah, riset, cek fakta | LLM via API (mis. Claude) dengan pencarian web | Anthropic menyerahkan hak atas output ke pelanggan; ada ganti rugi IP untuk pemakaian berbayar | [V] ([Anthropic](https://www.anthropic.com/legal/commercial-terms)) |
| Animasi | Remotion (React) | Gratis untuk individu/tim ≤3 orang | [BV] ([Remotion](https://www.remotion.dev/docs/license/pricing)) |
| Suara | TTS berlisensi komersial | ElevenLabs: komersial mulai Starter US$6; Free tanpa lisensi komersial. Azure: 6 suara id-ID | [V] ([ElevenLabs](https://elevenlabs.io/pricing)) |
| Subtitle | Whisper | MIT | [V] ([GitHub](https://github.com/openai/whisper)) |
| Encode | FFmpeg | — | [BV] |
| Dashboard web | **Sudah ada:** Python standard library (`dashboard/server.py`) + HTML/JS tanpa framework | Hanya 127.0.0.1, belum ada login; login wajib sebelum dibuka dari HP | [V] |
| Notifikasi | Telegram bot atau email | — | (inferensi) |
| Data | **Sudah ada:** file JSON/teks per video (`pipeline.json`, `script.txt`, `logs/`). SQLite baru perlu saat metrik dan jadwal masuk | — | [V] |
| Publisher | YouTube Data API, Instagram/Facebook Graph API, TikTok Content Posting API | [Bagian 6](#6-publikasi-otomatis-ke-semua-platform) | [V] |
| Server | PC yang selalu hidup atau VPS dengan Node, Chrome headless, FFmpeg | Render Remotion butuh CPU/RAM cukup | (inferensi) |

---

## 14. Struktur folder

Struktur repo sejak **13 Des 2026**. Kode, template, dan dokumen masuk git; media, arsip, dan mesin Rickstyle tidak (lihat `.gitignore`).

```text
animate/
├── README.md                  # mulai dari sini: apa, cara menjalankan, peta folder
├── PLAN.md                    # rencana produk, status, dan pengembangan lanjut
├── CLAUDE.md                  # aturan kerja untuk agen AI di repo ini
├── dashboard/                 # kode web ai.nimate: server.py + static/
├── pipelines/<nama>/          # template: alur.json, pip-<nama>.md, versi/vN/
├── channels/<slug>/           # channel.json, pipeline/ (salinan), arsip-pipeline/, videos/
├── rickstyle/                 # mesin Rickstyle: repo git terpisah (ai-animate-workflow)
├── ps2/                       # alat pipeline PS2 Sitcom: prompt, finish.sh, burn_subs.sh
├── docs/
│   ├── rencana/               # rancangan-web.md, rickstyle.md
│   ├── referensi/             # aturan-monetisasi.md, checklist-upload.md, spec-video.md, template-naskah.md
│   ├── riset/                 # reports/ (laporan) dan research_notes/ (catatan per riset)
│   └── catatan/               # catatan pemilik: rancangan awal, evaluasi gaya, referensi gaya
├── contoh/                    # contoh render dan shot
└── archives/                  # arsip lama dan video yang diarsipkan dashboard
```

Satu folder video (di `channels/<slug>/videos/`, atau di `rickstyle/projects/` untuk channel lama):

```text
<video>/
├── script.txt  facts.md       # naskah dan sumber fakta
├── script_versi/              # naskah lama, disimpan setiap kali diedit
├── pipeline.json              # keputusan gerbang + riwayat, QA, kiriman GPU, permintaan naskah AI
├── logs/<waktu>_<jenis>.log   # satu file per proses; tidak pernah ditimpa
├── preview/                   # bahan Gerbang Video Preview (Rickstyle: blender/, gpu_renders/)
└── rendered/*.mp4             # video akhir; yang terbaru dipakai Gerbang Akhir
```

Aturannya: render dan ekspor tidak pernah ditimpa (versi baru diberi akhiran `_2`, `_v2`); video yang dihapus dari dashboard dipindah ke `archives/`, bukan dihapus; data bisa dipindah ke folder lain dengan `ANIMATE_ROOT`.

---

## 15. Data

Sekarang semua data berupa file, tanpa database:

| File | Isi |
|---|---|
| `pipelines/<nama>/alur.json` | Model naskah, alat produksi, batas durasi, QA gerak, gerbang |
| `channels/<slug>/channel.json` | Nama, tema, bahasa, batas draf, preview otomatis, folder video |
| `<video>/pipeline.json` | Keputusan tiap gerbang dengan sidik berkas yang disetujui, riwayat (setuju, tolak + alasan, edit), hasil QA, kiriman GPU |
| `<video>/logs/*.log` | Log tiap proses, baris bertanda waktu, diakhiri `== selesai`, `== gagal`, atau `== dibatalkan` |

SQLite baru dibutuhkan saat jadwal terbit, metrik, dan biaya dibuat ([bagian 19](#19-pengembangan-lanjut)). Rancangan skemanya:

<details><summary>Rancangan skema SQLite (belum dipakai)</summary>

```sql
CREATE TABLE channels (
  id        INTEGER PRIMARY KEY,
  slug      TEXT UNIQUE NOT NULL,          -- fauna-flora
  bahasa    TEXT NOT NULL,                 -- id
  aktif     INTEGER DEFAULT 1,
  dijeda    INTEGER DEFAULT 0,             -- 1 bila rem otomatis aktif
  alasan_jeda TEXT
);

CREATE TABLE videos (
  id           INTEGER PRIMARY KEY,
  channel_id   INTEGER REFERENCES channels(id),
  slug         TEXT UNIQUE NOT NULL,
  judul_kerja  TEXT,
  pilar        TEXT,                       -- peliharaan|hewan_liar|tumbuhan_unik|...
  status       TEXT,                       -- ide|riset|naskah|menunggu_naskah|naskah_disetujui|storyboard|produksi|qc|paket|menunggu_video|disetujui|terbit|ditolak|dibuang|butuh_perhatian
  percobaan    INTEGER DEFAULT 0,          -- jumlah ulang tahap saat ini
  durasi_detik REAL,
  sensitif     INTEGER DEFAULT 0,
  created_at   TEXT
);

CREATE TABLE sources (
  id        INTEGER PRIMARY KEY,
  video_id  INTEGER REFERENCES videos(id),
  klaim     TEXT NOT NULL,
  url       TEXT,
  kekuatan  TEXT                           -- kuat|sedang|lemah
);

CREATE TABLE checks (                      -- hasil pemeriksa otomatis
  id        INTEGER PRIMARY KEY,
  video_id  INTEGER REFERENCES videos(id),
  tahap     INTEGER,
  nama      TEXT,                          -- durasi|kemiripan|fakta|safe_zone|...
  lolos     INTEGER,
  detail    TEXT
);

CREATE TABLE approvals (                   -- keputusan manusia
  id         INTEGER PRIMARY KEY,
  video_id   INTEGER REFERENCES videos(id),
  gerbang    INTEGER,                      -- 1 = naskah, 2 = video
  keputusan  TEXT,                         -- setujui|edit|revisi|tolak|buang
  diff_edit  TEXT,                         -- perubahan naskah oleh manusia (Gerbang 1)
  alasan     TEXT,
  oleh       TEXT,
  waktu      TEXT
);

CREATE TABLE publications (
  id          INTEGER PRIMARY KEY,
  video_id    INTEGER REFERENCES videos(id),
  platform    TEXT,
  jadwal_at   TEXT,
  terbit_at   TEXT,
  url         TEXT,
  status      TEXT,                        -- terjadwal|terbit|gagal|dibatalkan
  label_ai    INTEGER,
  bersponsor  INTEGER,
  ecommerce   TEXT                         -- satu per postingan
);

CREATE TABLE metrics (
  id              INTEGER PRIMARY KEY,
  publication_id  INTEGER REFERENCES publications(id),
  hari_ke         INTEGER,                 -- 1|3|7|28
  views           INTEGER,
  avg_watch_detik REAL,
  pct_ditonton    REAL,
  likes           INTEGER,
  komentar        INTEGER,
  shares          INTEGER,
  pengikut_baru   INTEGER
);

CREATE TABLE affiliate (
  id             INTEGER PRIMARY KEY,
  publication_id INTEGER REFERENCES publications(id),
  program        TEXT,
  produk         TEXT,
  klik           INTEGER,
  pesanan        INTEGER,
  komisi_idr     REAL
);

CREATE TABLE alerts (
  id         INTEGER PRIMARY KEY,
  channel_id INTEGER REFERENCES channels(id),
  jenis      TEXT,                         -- pelanggaran|klaim_hak_cipta|upload_gagal|biaya
  pesan      TEXT,
  selesai    INTEGER DEFAULT 0,
  waktu      TEXT
);

CREATE TABLE costs (
  id         INTEGER PRIMARY KEY,
  channel_id INTEGER REFERENCES channels(id),
  bulan      TEXT,
  item       TEXT,                         -- llm_api|tts|server|scheduler
  biaya_idr  REAL
);
```

</details>

---

## 16. Risiko dan mitigasi

| Risiko | Dasar | Mitigasi |
|---|---|---|
| **Otomasi penuh dianggap produksi massal** → monetisasi seluruh kanal dicabut | YouTube 1311392 [V] | Pemeriksa kemiripan; variasi storyboard; persona khas; kuota rendah dan naik pelan; verifikasi manusia tiap video |
| Video hewan-dalam-bahaya atau mengganggu | YouTube 1311392 [V] | Larangan di konfigurasi + cek otomatis + checklist verifikasi |
| Channel dianggap *made for kids* | YouTube 13376398 [V]; Instagram Gifts [V] | Rancang untuk penonton umum; isi status dengan jujur |
| Fakta salah (mitos hewan banyak beredar) | (inferensi) | Dua sumber untuk klaim angka; LLM kedua sebagai pemeriksa fakta; manusia cek fakta utama |
| Klaim khasiat tanaman/obat hewan | YouTube 1311392 [V] | Daftar larangan; flag `sensitif` |
| Video terbit tanpa dicek | (inferensi) | Publisher hanya membaca video berstatus `disetujui`; tidak ada mode lewati |
| Token dan biaya render terbuang untuk naskah yang kurang tepat | (inferensi) | Gerbang 1: produksi hanya untuk naskah yang disetujui; edit langsung di dashboard |
| TikTok API belum diaudit → video privat | [V] | Jalur sementara (Buffer atau notifikasi HP); ajukan audit sejak awal |
| Akun bisnis TikTok (untuk Buffer) mengganggu afiliasi | [BV] | Cek syarat TikTok Shop sebelum pindah tipe akun |
| Unggahan beruntun memicu demonetisasi otomatis | ALS Cyborg [BV] | Maksimal 1 video/hari per channel; jeda antar-video |
| Biaya API membengkak saat ulang tahap | (inferensi) | Batas ulang 2 kali; batas biaya bulanan memicu jeda |
| Dashboard dibobol → orang lain bisa menyetujui video | (inferensi) | Login wajib, kata sandi kuat, token API disimpan terenkripsi di server |
| Banyak channel dianggap menghindari sanksi | YouTube [V] | Tema benar-benar beda; jangan buka channel baru untuk lolos dari pembatasan |
| Pelanggaran klausul 7.2(e) Shopee | [V] | Tanpa nama toko di video; satu e-commerce per postingan |
| Klaim hak cipta musik | [V] | Tanpa musik pihak ketiga; ≤60 detik; rem otomatis |
| Hak cipta atas output AI murni lemah | UU 28/2014 [BV] | Simpan bukti keputusan kreatif manusia ([bagian 18](#18-bukti-proses-untuk-banding)) |
| Salah tarif pajak | DJP [V, kutipan pejabat via media] | Catat pemasukan dan biaya; konsultasi pajak |

---

## 17. Biaya perkiraan

Semua **perkiraan**; harga berubah. Hanya angka yang ada di riset.

| Item | Pilihan | Biaya | Status |
|---|---|---|---|
| Animasi | Remotion (≤3 orang) | Gratis | [BV] |
| Subtitle | Whisper | Gratis | [V] |
| TTS | ElevenLabs Starter | US$6/bulan, lisensi komersial | [V] ([ElevenLabs](https://elevenlabs.io/pricing)) |
| TikTok sementara | Buffer Free / Essentials | Gratis (3 channel) / US$5 per channel per bulan | [V] ([Buffer](https://buffer.com/pricing)) |
| API YouTube, Meta, TikTok | — | Tidak ada biaya di riset | — |
| LLM API | Claude atau lainnya | **Tidak ada data harga di riset.** Otomasi penuh + cek fakta memakai lebih banyak token. | — |
| Server | PC sendiri atau VPS | Tidak ada data di riset | — |
| Musik | Tidak dipakai | Gratis | — |

---

## 18. Bukti proses untuk banding

Dengan otomasi penuh, kontribusi manusia lebih kecil, jadi bukti proses makin penting. Simpan per video:

- `approval_naskah.json` dan `approval_video.json`: siapa menyetujui, kapan, checklist yang dicentang, catatan revisi, dan suntingan naskah oleh manusia.
- Riwayat penolakan dan revisi, termasuk aturan baru yang lahir dari penolakan.
- `persona.md` dan `config.yaml` channel: bukti arah kreatif yang dirancang manusia.
- `02_riset.md` dengan sumber tiap klaim, `04_storyboard.json`, file proyek Remotion, `assets/LICENSES.md`.
- Komponen animasi buatan sendiri (karakter, latar) di `remotion/src/components/`.

Banding penolakan YPP bisa diajukan dalam 21 hari [V] ([YouTube Help 72851](https://support.google.com/youtube/answer/72851?hl=en)). Alur banding untuk demonetisasi belum terverifikasi. Perlindungan hak cipta untuk output AI murni lemah [BV]; desain karakter, persona, dan keputusan editorial manusia adalah bagian yang paling bisa diklaim (inferensi).

---

## 19. Pengembangan lanjut

Fitur di bawah ini **disembunyikan dari dashboard** (13 Des 2026) karena belum berjalan; tombol atau isian yang tidak berpengaruh membingungkan. Urutan = usulan prioritas. Alasan dan sumber: [laporan riset](docs/riset/reports/Riset%20pipeline%20video%20pendek%20AI.md).

| # | Fitur | Isi | Catatan |
|---|---|---|---|
| 1 | **Proses tahan restart** | Proses panjang (agen Blender, render) tetap tercatat walau server mati: `status.json` per proses (pid, detak, sesi Claude), status *Terputus* dengan tombol lanjutkan atau ulang. Agen dijalankan tanpa `--no-session-persistence`, `session_id` dan stream-json disimpan (sekaligus biaya per video dari `total_cost_usd`); batas 3 jam ditandai *Melebihi batas waktu*, bukan *Gagal* | Sekarang proses ikut berhenti bersama server dan lognya ditandai *Terputus* |
| 2 | **Cek kemiripan** (sebagian jalan) | Sudah: Gerbang Naskah menampilkan naskah paling mirip di channel (frasa 3 kata yang sama + kalimat pembuka). Belum: keyframe dan ambang yang diuji | Rem utama terhadap kebijakan *inauthentic content* YouTube |
| 3 | **Publisher YouTube** | Unggah lewat Data API dengan `publishAt`, label konten sintetis (`containsSyntheticMedia`), catat URL dan status (antre, terbit, gagal) | Kuota unggah sudah longgar (bagian 0). Butuh OAuth dan login dashboard |
| 4 | Jadwal terbit | Kuota per minggu, maksimal per hari, jam terbit per channel (rencana Rickstyle ID: 4/minggu, 1/hari, 18:00 WIB) | Dihapus dari Pengaturan channel sampai publisher ada |
| 5 | Akun platform | Hubungkan akun YouTube, Instagram (akun profesional), Facebook Page per channel; pantau kesehatan token | Butuh login dashboard |
| 6 | TikTok, Instagram, Facebook | Instagram Reels dan Facebook Reels lewat Graph API (`is_ai_generated`); TikTok lewat unggah manual atau draf/inbox | TikTok tanpa audit hanya privat (bagian 0) |
| 7 | Metrik | Tarik metrik hari ke-1, 3, 7, 28: views *engaged*, *stayed to watch*, rata-rata persen ditonton, pelanggan; bandingkan dengan median channel di umur yang sama | `videos.batchGetStats` (YouTube) |
| 8 | Biaya | Catat biaya API per video; batas biaya per bulan per channel (rencana Rickstyle ID: Rp500.000) dan global; perkiraan biaya + persetujuan sebelum langkah berbayar (ElevenLabs, Higgsfield, Google AI Studio, Vast.ai) | Kunci API layanan ini disembunyikan dari Konfigurasi sampai dipakai |
| 9 | Starter terjadwal | Naskah otomatis dari bank ide per channel, berhenti di batas draf; cek fakta oleh LLM kedua; sumber minimal per klaim | Sekarang naskah dibuat lewat tombol + Naskah |
| 10 | Tulis ulang dari alasan tolak | Tombol yang mengirim alasan penolakan ke AI untuk revisi naskah; riwayat mencatat penulis (manusia/agen); keputusan tambahan *Setujui dengan catatan* dan *Buang + alasan* | Sekarang: Edit manual, lalu periksa lagi |
| 11 | Login | Wajib sebelum dashboard dibuka dari HP atau jaringan lain | — |
| 12 | Penghasilan | Total afiliasi, Gifts/Stars, endorse, iklan semua channel | Setelah publisher dan metrik |
| 13 | Riset & Analisis | Catatan ide manual per channel (bukan pemindai tren otomatis) | Hasilnya masuk bank ide |
| 14 | Paket render laptop | Paket zip + `RENDER_PAKET.bat` untuk render penuh di laptop teman, dan unggah hasilnya dari dashboard | Masih bisa dari terminal: `rickstyle/tools/pack_render.py`; hasil mp4 disalin ke `rendered/`. Alternatif: Flamenco 3.9 (butuh drive bersama) |
| 15 | Label AI per platform | Satu keputusan label AI per video, dipetakan ke tiap platform | Bersama publisher |

Yang sengaja **tidak** akan dibuat: unggah lewat otomasi browser (rapuh), puluhan pilihan provider, antrean Redis, posting massal. Alasan di laporan riset.

