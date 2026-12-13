# Template Naskah — Naskah 30–60 Detik, Storyboard, dan Sumber Klaim

> Dipakai agent di tahap 1–4 dan 7 di [PLAN.md](../../PLAN.md). Contoh di bawah memakai channel **Fauna & Flora**. Aturan yang dirujuk: [aturan-monetisasi.md](aturan-monetisasi.md).

## Aturan singkat

- Durasi 30–60 detik. Riset tidak memberi angka kata per detik; ukur sendiri dengan TTS/suara yang dipakai dan catat di `stage_runs`.
- Satu bahasa saja. Jangan campur.
- Tidak menyebut nama toko, marketplace, atau ajakan khusus platform. Tautan hanya di caption per platform.
- Setiap klaim faktual punya sumber di tabel sumber.
- Tiap video beda cerita dan susunan. Komponen animasi boleh dipakai ulang, tetapi urutan adegan, contoh, dan sudut pandang harus baru. YouTube melarang konten yang "tampak dibuat dengan templat" [V] ([YouTube Help 1311392](https://support.google.com/youtube/answer/1311392?hl=en)).
- Narator/maskot tidak tampil sebagai "pakar" di kesehatan, hukum, keuangan, atau politik [V] (sumber sama). Untuk tema ini: tidak ada klaim khasiat tanaman obat atau saran pengobatan hewan.
- Tidak ada adegan hewan terluka, mati, disiksa, atau dalam bahaya sebagai daya tarik [V] (sumber sama). Predator boleh dijelaskan, tetapi tanpa adegan sadis.
- Ditujukan untuk penonton umum (remaja dan dewasa), bukan konten anak.
- Gaya narasi mengikuti `channels/<channel>/persona.md` supaya channel punya suara yang khas.
- Template di bawah adalah **daftar periksa isi, bukan urutan wajib**. Ubah susunannya antarvideo.

---

## 1. Kartu ide (tahap 1)

```markdown
# Ide: <judul kerja>
- Slug: 2026-12-03_putri-malu
- Pilar: tumbuhan_unik
- Pertanyaan penonton: "Kenapa putri malu menutup daunnya kalau disentuh?"
- Kenapa menarik: ...
- Bisa dijelaskan dalam 60 detik? ya / tidak
- Produk relevan (opsional, untuk caption): bibit, pot, media tanam
- Masuk daftar larangan (hewan menderita, klaim obat, satwa dilindungi, konten anak)? ya / tidak
- Mirip video lama? <slug video lama atau "tidak">
- Skor agent (1–5): minat __ / kejelasan __ / peluang afiliasi __ / skor pilar dari metrik __
- Keputusan agent: lanjut / buang — alasan:
```

## 2. Naskah (tahap 3)

```markdown
# Naskah: <judul kerja>
Versi: v1 | revisi-N (setelah catatan dari dashboard)
Bahasa: id
Persona: <nama persona dari persona.md>
Target durasi: __ detik | Jumlah kata: __

## Pembuka (0–3 dtk)
<pertanyaan, fakta mengejutkan, atau situasi sehari-hari — variasikan jenisnya antarvideo>

## Konteks (±3–10 dtk)
<kenapa ini penting bagi penonton>

## Penjelasan inti (±10–45 dtk)
<1–3 poin. Tiap klaim diberi penanda [K1], [K2], ...>

## Contoh atau analogi (opsional)
<contoh dari kehidupan sehari-hari; harus baru, bukan analogi video lain>

## Penutup (±45–60 dtk)
<kesimpulan atau tips praktis; ajakan umum tanpa nama platform/toko, mis. "simpan video ini">

## Catatan agent
- Klaim lemah yang sudah dihapus atau dilunakkan: ...
- Hasil pemeriksa fakta (LLM kedua): lolos / catatan: ...
- Skor kemiripan dengan video terdekat: __ (slug: ...)
- Sudut pandang khas yang dipakai: ...

## Catatan revisi dari dashboard (bila ada)
- Catatan manusia:
- Apa yang diubah agent:
```

Naskah ini masuk **Gerbang 1** di dashboard bersama kartu ide dan tabel sumber. Storyboard dan produksi baru jalan setelah disetujui. Simpan setiap versi (`03_naskah.md` terbaru, versi lama di `03_naskah_v1.md`, dst.). Riwayat revisi, suntingan manusia, dan `approval_naskah.json` adalah bukti keputusan manusia untuk banding demonetisasi.

## 3. Tabel sumber klaim (tahap 2)

Simpan di `02_riset.md`. Isinya juga masuk tabel `sources` di SQLite.

| Kode | Klaim di naskah | Sumber (URL) | Jenis sumber | Kekuatan | Lolos cek fakta |
|---|---|---|---|---|---|
| K1 | ... | https://... | lembaga ilmiah / basis data spesies / jurnal / museum / media / blog | kuat / sedang / lemah | ya / tidak |
| K2 | ... | https://... | ... | ... | ... |

Aturan:
- Klaim berupa angka (umur, ukuran, kecepatan, jumlah) wajib punya 2 sumber dan ditampilkan menonjol di dashboard untuk dicek manusia.
- Blog atau video lain tidak boleh jadi sumber tunggal. Mitos hewan banyak beredar di internet.
- Klaim "lemah" dihapus atau dilunakkan ("menurut sebagian sumber...") sebelum naskah final.
- Bila menyebut spesifikasi produk, samakan dengan listing resmi. Pedoman AI Shopee Video (halaman SG) melarang AI mengubah fitur, ukuran, atau warna produk [V] ([Shopee SG 201777](https://help.shopee.sg/10/article/201777-Shopee-Video-AI-Generated-Content-Guidelines)).

## 4. Storyboard (tahap 4)

Simpan sebagai `04_storyboard.json`. Satu objek per adegan.

```json
{
  "slug": "2026-12-03_putri-malu",
  "channel": "fauna-flora",
  "bahasa": "id",
  "durasi_target_detik": 45,
  "variasi": {"jenis_pembuka": "pertanyaan", "tata_letak": "close-up-lalu-lebar"},
  "adegan": [
    {
      "no": 1,
      "mulai_detik": 0.0,
      "selesai_detik": 3.0,
      "voiceover": "Sentuh sedikit saja, daunnya langsung menutup. Kenapa?",
      "teks_layar": "Malu beneran?",
      "visual": "Jari menyentuh daun putri malu, daun menutup berurutan",
      "komponen": ["Tangan", "DaunPutriMalu"],
      "props": {"kecepatan_menutup": "cepat", "latar": "halaman_rumah"},
      "klaim": [],
      "sfx": "sfx/desir_daun.wav",
      "catatan_safe_zone": "teks di pita tengah"
    },
    {
      "no": 2,
      "mulai_detik": 3.0,
      "selesai_detik": 12.0,
      "voiceover": "...",
      "teks_layar": "...",
      "visual": "...",
      "komponen": ["..."],
      "props": {},
      "klaim": ["K1"],
      "sfx": null,
      "catatan_safe_zone": ""
    }
  ]
}
```

Tabel ringkas yang ditampilkan di halaman detail dashboard:

| No | Waktu | Voiceover | Teks layar | Visual | Klaim | SFX |
|---|---|---|---|---|---|---|
| 1 | 0–3 dtk | ... | ... | ... | — | ... |
| 2 | 3–12 dtk | ... | ... | ... | K1 | — |

Cek otomatis sebelum lanjut ke produksi:
- [ ] Durasi total 30–60 detik.
- [ ] Tidak ada adegan hewan menderita atau menakutkan sebagai daya tarik.
- [ ] Urutan adegan dan jenis pembuka berbeda dari 5 video terakhir.
- [ ] Semua klaim di adegan ada di tabel sumber.
- [ ] Tidak ada nama toko atau ajakan khusus platform.
- [ ] Semua SFX/aset tercatat di `assets/LICENSES.md`.
- [ ] Tidak ada musik pihak ketiga.

## 5. Paket caption per platform (tahap 7)

Satu file per platform di `07_paket/`. Lengkapi dengan [checklist-upload.md](checklist-upload.md).

```markdown
# <platform>
- Judul (YouTube): ...
- Caption: ...
- Hashtag: ...
- Sampul: render/cover_<platform>.png
- Label AI: ya / tidak — alasan:
- Bersponsor/paid promotion: ya / tidak — brand:
- E-commerce di konten ini (satu saja): shopee | tiktokshop | youtube_shopping | tidak ada
- Tautan/produk: ...
```
