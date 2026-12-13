# Checklist Upload — Aturan Sebelum Terbit

> Dicek per **29 Nov 2026**. Aturan berubah; bukan nasihat hukum. Label [V]/[BV] dan sumber lengkap: [aturan-monetisasi.md](aturan-monetisasi.md). Alur kerja: [PLAN.md](../../PLAN.md) tahap 6–7 dan [dashboard](../../PLAN.md#5-dashboard-web-monitoring-dan-verifikasi).

Sistem berjalan otomatis, jadi daftar ini dipakai dengan dua cara:

| Pemakai | Cara |
|---|---|
| **Pipeline** (tahap 6–7) dan **publisher** | Setiap butir diterjemahkan jadi pemeriksaan otomatis. Video yang gagal tidak masuk antrian verifikasi. |
| **Manusia** di dashboard | Melihat hasil cek otomatis per butir, lalu mencentang checklist verifikasi di bagian D sebelum menekan **Setujui**. |

Hasil cek disimpan di `channels/<channel>/videos/<slug>/06_qc.json` dan `07_paket/`.

## A. Master file (sekali, untuk semua platform)

- [ ] Durasi 30–60 detik. (Short >1 menit dengan klaim hak cipta apa pun diblokir global [V] — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en))
- [ ] Format sesuai [spec-video.md](spec-video.md): MP4, H.264 + AAC 48 kHz, 1080×1920, 30 fps konstan.
- [ ] Tidak ada watermark/logo aplikasi lain (CapCut, TikTok, dll.). (TikTok menganggap watermark lain tidak orisinal [BV] — [TikTok originality policy](https://www.tiktok.com/creator-academy/article/tiktok-originality-policy))
- [ ] Tidak ada musik pihak ketiga. Hanya voiceover + SFX buatan sendiri atau berlisensi (catat di `assets/LICENSES.md`).
- [ ] Tidak ada nama toko, nama marketplace, atau ajakan khusus platform di audio/visual ("cek keranjang kuning", "link di bio Shopee").
- [ ] Teks penting di pita tengah frame (safe zone).
- [ ] Visual produk (bila ada) tidak mengubah fitur, ukuran, atau warna dari listing. (Pedoman AI Shopee Video, halaman SG [V] — [Shopee SG 201777](https://help.shopee.sg/10/article/201777-Shopee-Video-AI-Generated-Content-Guidelines))
- [ ] Topik bukan kesehatan/hukum/keuangan/politik yang dibawakan narator AI sebagai "pakar". [V] — [YouTube Help 1311392](https://support.google.com/youtube/answer/1311392?hl=en)
- [ ] Cek kemiripan dengan video lama lolos; judul dan deskripsi tidak sama dengan video sebelumnya.
- [ ] Tidak ada adegan hewan terluka, mati, disiksa, atau dalam bahaya sebagai daya tarik. (Contoh resmi konten yang tidak bisa dimonetisasi mencakup video hewan-dalam-bahaya yang berulang [V] — [YouTube Help 1311392](https://support.google.com/youtube/answer/1311392?hl=en))
- [ ] Tidak ada klaim khasiat tanaman obat atau saran pengobatan hewan. [V] (sumber sama)
- [ ] Tidak mempromosikan jual-beli satwa/tumbuhan dilindungi atau hewan hidup. [BV]
- [ ] Gaya dan bahasa untuk penonton umum, bukan konten anak (kanal *made for kids* tidak bisa YouTube Shopping; akun fokus anak tidak bisa Instagram Gifts). [V]
- [ ] Maksimal 1 video per hari per channel; ada jeda dari unggahan sebelumnya (pelajaran kasus ALS Cyborg [BV]).
- [ ] Naskah lolos Gerbang 1 sebelum produksi, dan video lolos Gerbang 2 (status `disetujui`). Publisher menolak video tanpa persetujuan.

## B. Per platform

### YouTube Shorts

- [ ] Judul dan deskripsi berbahasa Indonesia, berbeda dari video lain.
- [ ] Label AI ("AI use" di Attributes) **hanya bila ada konten realistis**. Animasi AI dan bantuan produksi (naskah, thumbnail, takarir, kloning suara sendiri) dikecualikan. [V] — [YouTube Help 14328491](https://support.google.com/youtube/answer/14328491?hl=en)
- [ ] Centang **paid promotion** bila ada sponsor, endorsement, atau hubungan komersial lain. [V] — [YouTube Help 154235](https://support.google.com/youtube/answer/154235?hl=en)
- [ ] Tag produk YouTube Shopping (hanya setelah masuk YPP dan menerima Commerce Products Module). [V] — [YouTube Help 13376398](https://support.google.com/youtube/answer/13376398?hl=en)
- [ ] Tidak mengandalkan tautan eksternal di deskripsi Shorts (status bisa-diklik belum diverifikasi [BV]).
- [ ] Bukan *made for kids* bila ingin YouTube Shopping (kanal anak dikecualikan). [V]

### TikTok

- [ ] Caption berbahasa Indonesia.
- [ ] Label **AI-generated** dinyalakan (wajib untuk AIGC realistis; untuk animasi, melabeli berisiko rendah). [BV, cuplikan resmi] — [TikTok Community Guidelines](https://www.tiktok.com/safety/en/policies-and-engagement/integrity-authenticity)
- [ ] **Toggle pengungkapan konten** dinyalakan bila mempromosikan merek/produk/jasa, termasuk sampel gratis. [BV, cuplikan resmi] — [TikTok Support](https://support.tiktok.com/en/business-and-creator/creator-and-business-accounts/commercial-use-of-music-on-tiktok?lang=en)
- [ ] Tambahkan #iklan untuk sampel gratis TikTok Shop (saran laporan riset).
- [ ] Keranjang produk TikTok Shop hanya bila status Afiliasi (≥600 pengikut). Di bawah 600: hanya "Link-Share Only". [V] — [Seller Center ID](https://seller-id.tokopedia.com/university/essay?knowledge_id=6837812658128641)
- [ ] Tidak ada tautan Shopee/Lazada di konten yang sama dengan keranjang TikTok Shop (inferensi: satu e-commerce per konten).
- [ ] Jika menambah musik di aplikasi untuk video afiliasi: hanya Commercial Music Library. [BV]
- [ ] Ada unggahan dalam 28 hari terakhir (syarat afiliasi). [V]

### Instagram Reels

- [ ] Akun profesional.
- [ ] Caption berbahasa Indonesia.
- [ ] Label **AI info** bila ada video fotorealistis atau audio realistis (untuk kartun: aman bila diungkap). [BV] — [postora](https://www.postora.org/blog/ai-generated-content-labels-social-media-2026)
- [ ] Label **Paid partnership** untuk setiap imbalan, termasuk produk gratis (hanya bisa di aplikasi). [BV, cuplikan resmi] — [Instagram Help](https://help.instagram.com/1123581461537025/)
- [ ] Bila memakai maskot AI sebagai "pembawa acara" akun: pertimbangkan label profil "AI-generated profile". [BV] — [influencerdaily](https://influencerdaily.com/instagram-tightens-rules-ai-generated-profiles/)
- [ ] Tautan afiliasi hanya di bio/link sticker; satu e-commerce per konten.
- [ ] Bukan *collaborative post* bila ingin Gifts. [V] — [Instagram Help](https://help.instagram.com/738469380549477)

### Facebook Reels

- [ ] Unggah ke **Page** (monetisasi dan Reels API terikat Page). [V] — [Meta Developers](https://developers.facebook.com/docs/video-api/guides/reels-publishing)
- [ ] Caption berbahasa Indonesia.
- [ ] Flag/label AI dinyalakan (`is_ai_generated` bila lewat API). [V]
- [ ] Durasi 3–90 detik (master 30–60 sudah aman). [V]

### Shopee Video (opsional)

- [ ] Toggle **AI-generated** dinyalakan. Tidak mengungkap = 12 poin penalti + video dihapus (halaman SG). [V, halaman SG] — [Shopee SG 201777](https://help.shopee.sg/10/article/201777-Shopee-Video-AI-Generated-Content-Guidelines)
- [ ] **Hanya tautan/produk Shopee.** Dilarang menautkan platform e-commerce lain dalam konten (kl. 7.2(e)). [V] — [Shopee Help 71217](https://help.shopee.co.id/portal/article/71217)
- [ ] Caption tanpa *clickbait*, tanpa giveaway/undian, tanpa *link masking*. [V]
- [ ] Tidak mengunggah konten berulang ke audiens yang sama. [V]
- [ ] Spesifikasi produk di video sama persis dengan listing. [V, halaman SG]
- [ ] Cek komisi di layar Rincian Komisi (batas Rp10.000/pesanan belum terverifikasi [BV]).

### Pinterest (opsional)

- [ ] Akun Shopee Affiliate sudah ditautkan. [V] — [Pinterest Newsroom](https://newsroom.pinterest.com/en-sg/news/shopeexpinterest-affiliate-partnership/)
- [ ] Tag produk Shopee di Pin/video; tidak ada tautan e-commerce lain.

### X (opsional)

- [ ] Unggah file native (bukan unduhan dengan watermark platform lain). [BV] — [TechCrunch](https://techcrunch.com/2026/08/08/x-replaces-misaligned-revenue-sharing-program-with-original-content-rewards/)
- [ ] Caption singkat berbahasa Indonesia.

## C. Setelah terbit (otomatis)

- [ ] Publisher mencatat URL tiap platform di tabel `publications` (kolom `label_ai`, `bersponsor`, `ecommerce`).
- [ ] Publisher membaca ulang status postingan untuk memastikan label AI dan toggle bersponsor tersimpan. Bila tidak bisa dibaca lewat API (terutama lewat Buffer; halaman harganya tidak menyebut kontrol ini [V]), dashboard menampilkan tugas "cek label" untuk manusia.
- [ ] Arsip riset, naskah, storyboard, file proyek, dan `approval.json` tetap disimpan (bukti untuk banding).
- [ ] Bila platform mengirim peringatan atau klaim hak cipta: rem otomatis menghentikan publikasi channel ([PLAN.md bagian 5](../../PLAN.md#rem-otomatis)).

## D. Checklist verifikasi manusia (di dashboard)

### Gerbang 1: topik dan naskah (sebelum video dibuat)

- [ ] Topik menarik dan cocok dengan tema channel.
- [ ] Fakta utama benar; klaim angka punya sumber tepercaya.
- [ ] Alur jelas dan bisa dipahami dalam ≤60 detik.
- [ ] Nada sesuai persona channel.
- [ ] Tidak mirip video lama.
- [ ] Tidak masuk daftar larangan (hewan menderita, klaim obat, satwa dilindungi, konten anak).

### Gerbang 2: video jadi (sebelum terbit)

- [ ] Sudah menonton video sampai habis.
- [ ] Isi sesuai naskah yang disetujui; visual tidak salah menggambarkan hewan/tumbuhan.
- [ ] Tidak ada adegan hewan menderita atau menakutkan sebagai daya tarik.
- [ ] Suara dan subtitle jelas.
- [ ] Label AI dan toggle bersponsor sudah benar per platform.
- [ ] Produk afiliasi relevan dan hanya satu e-commerce per postingan.

## Matriks tautan e-commerce per konten

| Platform | Boleh | Jangan dicampur dengan |
|---|---|---|
| YouTube Shorts | Tag produk YouTube Shopping | Tautan e-commerce lain di konten yang sama |
| TikTok | Keranjang TikTok Shop | Shopee, Lazada |
| Instagram | Satu tautan afiliasi (bio/sticker) | E-commerce lain di post yang sama |
| Shopee Video | Produk Shopee | Semua e-commerce lain (kl. 7.2(e)) [V] |
| Pinterest | Tag produk Shopee | E-commerce lain |
| Lazada (bila dipakai) | Hanya di post/halaman bio terpisah | Konten Shopee |
