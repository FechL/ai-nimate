# Gaya: PS2 Sitcom

Sitkom pendek vertikal yang tampil seperti cutscene konsol awal 2000-an (era PS2). Cast tetap, format "Mm." yang berulang, subtitle kuning. Rincian lengkap dan prompt ada di ps2/SKILL.md dan ps2/ps2-sitcom-prompt-library.md.

## Provider (Google AI Studio lewat API langsung, kunci: GEMINI_API_KEY)
Memakai Gemini API dari AI Studio secara langsung, bukan connector Arcads atau Higgsfield.
- Gambar karakter dan lokasi: Nano Banana 2 (Gemini 3.1 Flash Image), 2K. Sheet karakter 4:3, lokasi 16:9.
- Video: Gemini Omni 1.2 Flash (`gemini-omni-1.2-flash`) di AI Studio, 9:16, klip 3-15 detik (15 detik muat sekali generate), audio dan dialog bawaan, sampai 6 gambar referensi. Veo 3.1 preview di Gemini API dilaporkan sudah dimatikan (22 Okt 2026), jadi model ini menggantikan Seedance di skill asli. Perkiraan sekitar $0,07 per detik di 720p (belum diverifikasi ulang, lihat docs/riset/reports/Harga Google AI Studio PS2.md).
- Suara: ikut dari model video, jadi `suara` = tanpa.
- Finishing lokal: `ps2/finish.sh` (potong fade, gabung, tampilan piksel kasar, percepat 1,5x), lalu `ps2/burn_subs.sh` (subtitle kuning).

## Tema ide
Kehidupan sehari-hari: belanja, nyetir, pindahan, uang, HP, keluarga. Format mansplaining: para pria saling paham sempurna, si wanita satu-satunya yang pakai logika.

## Cast (tetap, jangan diganti)
- DANTE, si "Mm." man: turtleneck hitam, kacamata bulat. Suara dalam, lambat, datar.
- ROCCO, si bro: training hijau, rambut keriting merah. Keras dan heboh.
- LUCIA, si wanita logis: blazer krem, kuncir tinggi. Tajam, cepat saat kesal.

## Gaya naskah
- Satu episode = 2 klip x 15 detik, 30-35 kata per klip, tiap kalimat di bawah 8 kata.
- Kalimat pertama diucapkan di detik 0, tanpa establishing shot.
- Urutan: Lucia bertanya hal jelas -> Dante jawab absurd diawali "Mm." -> Lucia membantah, Dante menimpali -> klip 2 Rocco datang dan setuju -> Dante dan Rocco sepakat -> Lucia facepalm diam, cut.
- Maksimal 2 karakter bicara per klip. Bahasa dialog: Inggris, aksen Amerika.

## Gaya animasi
Low-poly dengan faset datar terlihat, tekstur buram resolusi rendah, pencahayaan datar. Properti lelucon ditaruh di lokasi. Layar mati, papan tanpa huruf.

## Gaya suara
Dialog dihasilkan model video, lip-sync akurat, tanpa voice-over dan tanpa musik.

## Larangan
Teks terbaca di layar atau papan, logo dan merek, tokoh nyata atau karakter game yang ada, musik tanpa lisensi. Selalu tulis "adult" dan rentang usia di prompt karakter. Perkiraan biaya (gambar dan video) ditampilkan dan menunggu OK sebelum Proses jalan.
