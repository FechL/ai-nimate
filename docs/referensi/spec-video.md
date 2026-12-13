# Spesifikasi Video — Spesifikasi Master Export dan Safe Zone

> Dicek per **29 Nov 2026**. Label: [V] terverifikasi, [BV] belum terverifikasi, (inferensi). Sumber lengkap: [aturan-monetisasi.md#spesifikasi-video](aturan-monetisasi.md#spesifikasi-video).

Satu master untuk semua platform. Spesifikasi ini adalah irisan aman dari batas resmi. Skema gabungannya inferensi, tetapi setiap nilai berada di dalam batas resmi ([laporan riset](../riset/reports/Monetisasi%20video%20AI%20multiplatform.md)).

## 1. Master export

| Parameter | Nilai | Dasar | Status |
|---|---|---|---|
| Container | MP4 | FB Reels API: .mp4 | [V] ([Meta Developers](https://developers.facebook.com/docs/video-api/guides/reels-publishing)) |
| Rasio | 9:16 vertikal | Shorts: vertikal/persegi; FB 9:16 | [V] ([YouTube 15424877](https://support.google.com/youtube/answer/15424877?hl=en)) |
| Resolusi | 1080×1920 | FB: direkomendasikan 1080×1920, minimum 540×960 | [V] |
| Frame rate | 30 fps konstan | FB: 24–60 fps | [V] batas; nilai 30 (inferensi) |
| Video codec | H.264 (High profile, yuv420p) | FB: H.264/H.265 | [V] codec; profil [BV] |
| Bitrate video | ±8–12 Mbps VBR | — | [BV] (catatan riset) |
| Audio | AAC-LC stereo, 48 kHz, ≥128 kbps | FB: AAC 48 kHz ≥128 kbps | [V] |
| Durasi | **30–60 detik** | Shorts >1 menit + klaim = blokir global; FB API 3–90 detik | [V] |
| Faststart | `-movflags +faststart` | — | [BV] (catatan riset) |
| Ukuran file | Jauh di bawah 250 MB | TikTok iklan ≤500 MB | [V] TikTok iklan; target (inferensi) |
| Watermark | Tidak ada | TikTok: watermark lain = tidak orisinal | [BV] |
| Musik | Tidak ada musik pihak ketiga | [aturan-monetisasi.md#musik](aturan-monetisasi.md#musik) | [V]/[BV] |

Contoh perintah FFmpeg (perkiraan, sesuaikan):

```bash
ffmpeg -i render_remotion.mp4 -i voice.wav \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -r 30 -b:v 10M -maxrate 12M -bufsize 20M \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart -shortest master.mp4
```

Catatan: re-encode lewat FFmpeg/Remotion biasanya menghapus metadata C2PA, jadi label AI otomatis mungkin tidak muncul. Pasang label secara manual sesuai [checklist-upload.md](checklist-upload.md) [BV].

## 2. Safe zone

Tidak ada angka safe zone resmi untuk Shorts dan Reels organik. TikTok menyediakan **berkas overlay yang bisa diunduh**, bukan persentase [V] ([TikTok Ads Help](https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads)). Margin Meta yang sering dikutip berasal dari panduan iklan [BV] ([billo.app](https://billo.app/blog/meta-ads-safe-zones)).

| Area (1080×1920) | Margin | Piksel kira-kira | Status |
|---|---|---|---|
| Atas | ±14% | ±269 px | [BV] |
| Bawah | ±35% | ±672 px | [BV] |
| Kiri dan kanan | ±6% | ±65 px | [BV] |
| Pita aman untuk teks penting | ±15–60% tinggi frame dari atas | y ±288–1152 px | (inferensi dari catatan riset) |

```text
 0 px ┌──────────────────────┐
      │  header UI (±14%)    │  jangan taruh teks
~269  ├──────────────────────┤
      │                      │
~288  │  ┌────────────────┐  │
      │  │ PITA AMAN      │  │  subtitle, judul adegan,
      │  │ teks penting   │  │  angka kunci
~1152 │  └────────────────┘  │
      │                      │
~1248 ├──────────────────────┤
      │ caption, tombol, CTA │  jangan taruh teks
      │ UI platform (±35%)   │
1920  └──────────────────────┘
      ←65px→            ←65px→
```

Langkah cek: taruh berkas safe zone TikTok sebagai overlay di atas satu frame render; pastikan subtitle tidak tertutup (inferensi dari catatan riset).

## 3. Batas per platform (referensi)

| Platform | Batas | Status |
|---|---|---|
| YouTube Shorts | Vertikal/persegi sampai 3 menit; >1 menit + klaim hak cipta = diblokir | [V] ([15424877](https://support.google.com/youtube/answer/15424877?hl=en)) |
| Facebook Reels (API) | 3–90 detik; ≤60 detik bila sebagai Page story | [V] ([Meta Developers](https://developers.facebook.com/docs/video-api/guides/reels-publishing)) |
| Instagram Reels | ≤3 menit untuk rekomendasi ke non-pengikut | [BV] ([tryordinal](https://www.tryordinal.com/blog/how-long-can-an-instagram-reel-be)) |
| TikTok (iklan) | Minimum 540×960, ≤10 menit, ≤500 MB, bitrate ≥516 kbps | [V] ([TikTok Ads Help](https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads)) |
| TikTok API | video/mp4, video/quicktime, video/webm | [V] ([TikTok Developers](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post)) |
| Instagram API | File harus di URL publik | [V] ([Meta Developers](https://developers.facebook.com/docs/instagram-platform/content-publishing)) |

## 4. Subtitle

| Hal | Nilai | Status |
|---|---|---|
| Alat | Whisper large-v3 atau turbo (MIT) | [V] ([GitHub](https://github.com/openai/whisper)) |
| Akurasi | Beri naskah final sebagai `--initial_prompt` atau selaraskan naskah ke audio; periksa nama dan istilah | (inferensi dari catatan riset) |
| Penempatan | Dibakar (burn-in) di pita aman | (inferensi) |
| Bahasa | Sesuai `config.yaml` (`bahasa: id`); satu bahasa per akun | Keputusan proyek |
