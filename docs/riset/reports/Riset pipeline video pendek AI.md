# Gerbang manusia mengalahkan otomasi penuh untuk ai.nimate

Alat open-source dan komersial untuk video pendek faceless menunjukkan satu hal penting. Bagian tersulitnya bukan menghasilkan naskah, suara, atau visual. Yang sulit adalah menjaga status, peninjauan, dan penerbitan tetap andal. Untuk peninjauan, ai.nimate sudah lebih maju daripada semua generator open-source yang diperiksa. Tidak satu pun dari mereka punya status "menunggu persetujuan" atau catatan persetujuan yang terikat ke sidik isi. Dashboard Anda per 13 Desember 2026 sudah punya tiga gerbang berurutan (Naskah, Video Preview, Akhir), persetujuan yang terikat sidik berkas, riwayat keputusan, diff sejak disetujui, log per proses, tombol batal, dan status Terputus. Celah yang tersisa sempit tetapi nyata. Pertama, proses masih ikut mati bersama server karena status job hidup di memori. Kedua, keputusan gerbang hanya Setujui atau Tolak. Ketiga, pembatalan agen Claude memakai SIGTERM, yang membuang giliran yang sedang berjalan. Keempat, publisher, metrik, dan gerbang biaya belum ada. Semua celah ini sudah tercatat di PLAN.md bagian 19, dan riset ini mendukung urutan prioritasnya dengan beberapa koreksi. Lanskap platform Desember 2026 mendukung rancangan yang sempit dan ditinjau manusia. Unggah YouTube lewat proyek Google Cloud sendiri kini hanya memakan 1 unit dari kuota unggah khusus (100 unggahan/hari) dan sejak 2 November 2026 tidak lagi dipaksa privat. Sebaliknya, TikTok tetap mengunci klien tak teraudit ke mode privat, jadi jalur draf/inbox atau unggah manual adalah satu-satunya jalan realistis. Di sisi uang, kebijakan *inauthentic content* YouTube menghukum di tingkat channel. Mulai 1 Februari 2027, bagi hasil iklan Shorts mensyaratkan 10 juta qualified Shorts views per 90 hari, sehingga beberapa channel kecil berbahasa Indonesia/Inggris tidak akan hidup dari iklan Shorts. Yang sengaja ditinggalkan: tumpukan provider, Redis dan mesin antrean, auto-posting via cron, otomasi browser, audit TikTok untuk alat pribadi, Flamenco selama hanya ada satu laptop, Remotion Lambda, dan pemindai tren.

## Generator open-source terbesar tidak punya gerbang, dan di situ ai.nimate unggul

Peta proyeknya timpang. **MoneyPrinterTurbo (MPT) mendominasi dengan sekitar 149 ribu bintang dan rilis tiap 2–3 minggu**; rilis terakhir v1.3.12 pada 8 Desember 2026 ([MPT API](https://api.github.com/repos/harry0703/MoneyPrinterTurbo); [rilis MPT](https://github.com/harry0703/MoneyPrinterTurbo/releases)). Pesaing besarnya melambat:

- Pixelle-Video (30,9 ribu bintang) tidak di-push sejak Juni 2026 ([Pixelle API](https://api.github.com/repos/ATH-MaaS/Pixelle-Video)).
- MoneyPrinterV2 hanya mendapat dua commit sejak Juni ([MPV2 API](https://api.github.com/repos/FujiwaraChoki/MoneyPrinterV2)).
- short-video-maker (Remotion + MCP) sudah diarsipkan ([README short-video-maker](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)).
- ShortGPT dan MoneyPrinterPlus tidak tersentuh sejak awal 2025.

Jumlah bintang mencerminkan pemasaran (nama "money printer", komunitas berbahasa Mandarin), bukan mutu. Show HN untuk MPT hanya mendapat 2 poin ([HN](https://news.ycombinator.com/item?id=42150493)).

Pola terbaru justru paling mirip ai.nimate. **claude-faceless-shorts-creator** adalah kumpulan skill Claude Code yang merakit Remotion TSX. Proyek ini mewajibkan biaya disebut sebelum dibelanjakan, meminta Claude membaca render PNG seukuran layar ponsel, dan menjadikan telinga manusia penentu akhir mix audio ([README claude-faceless](https://github.com/hassancs91/claude-faceless-shorts-creator/blob/HEAD/README.md)).

Di semua proyek itu, peninjauan naskah hanyalah kotak teks yang bisa diedit sebelum menekan Generate. Padanan gerbang yang paling dekat adalah parameter `stop_at` di MPT. Parameter ini menghentikan task di tahap `script` atau `audio` lalu menandainya COMPLETE. Tahap berikutnya dijalankan sebagai task baru, bukan dari status "menunggu persetujuan" ([MPT task.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task.py)). **Tidak ada proyek yang menyimpan catatan persetujuan per tahap di folder video.**

ai.nimate sudah melakukannya. `pipeline.json` mengikat persetujuan ke sidik berkas. Gerbang kembali ke "Periksa ulang" saat isinya berubah, lengkap dengan "Perubahan sejak disetujui". Gerbang berikutnya ikut tidak berlaku, dan Tolak wajib disertai alasan. Model ini sama dengan cara GitHub mencatat keadaan diff saat PR disetujui lalu membatalkan persetujuan itu bila diff berubah ([GitHub: protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)). Wrike dan Adobe Workfront juga mereset persetujuan lama, atau menandainya "Withdrawn", saat versi baru diunggah ([Wrike](https://help.wrike.com/hc/en-us/articles/210325065); [Workfront](https://experienceleague.adobe.com/en/docs/workfront/using/review-and-approve-work/document-reviews-and-approvals/manage-asset-review-and-approval/upload-new-doc-version)). Aturan agar persetujuan tidak bisa dipicu oleh tautan GET juga sudah terpenuhi. Server hanya mendengarkan `127.0.0.1` dan setiap POST wajib membawa header `X-Pipeline: 1`.

### Dua kata keputusan yang belum ada, dan siapa yang mengubah naskah

Tolak di ai.nimate berarti "edit lalu periksa lagi", jadi maknanya sudah setara *Changes required*. Alat proofing punya kosakata yang lebih lengkap. **Ziflow memisahkan Approved, Approved with changes (perbaikan kecil tanpa versi baru), Changes required, dan Not relevant**, dan saat semua keputusan digabung, "Changes required" selalu menang ([Ziflow: perhitungan keputusan](https://help.ziflow.com/hc/en-us/articles/38343701869204)). Filestage memberi warna hijau, oranye, merah, dan abu-abu untuk tiap keputusan ([Filestage](https://help.filestage.io/en/articles/2562896-submit-your-review-decision)).

Dua kata yang belum ada di ai.nimate layak ditambahkan:

- **Setujui dengan catatan.** Untuk koreksi kecil yang tidak perlu ditinjau ulang.
- **Buang, dengan alasan.** Saat ini video dibuang lewat tombol Arsipkan, dan tombol itu tidak menyimpan alasan.

Alasan buang adalah bahan pelajaran yang paling berharga. Windmill menyimpan alasan penolakan sebagai bagian dari data run, dan GitHub mewajibkan komentar saat admin melewati reviewer ([Windmill](https://www.windmill.dev/docs/flows/flow_approval); [GitHub: reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)).

Setiap entri riwayat sebaiknya juga mencatat dua hal: `by` (manusia atau agen) dan nomor versi berkas yang diputuskan. Satu aturan keras tetap berlaku: **agen tidak pernah boleh menulis `approved`.** Preview otomatis setelah Gerbang Naskah boleh memicu agen, tetapi tidak pernah menyetujui atas namanya.

Naskah lama sudah tersimpan di `script_versi/`, dan tabnya ditandai *(edited)*. Lengkapi dengan sidecar kecil per versi yang berisi `author: human|agent`, sumber perubahan (edit atau tulis ulang AI), dan sidik. Ini akan penting begitu fitur "tulis ulang dari alasan tolak" (PLAN.md bagian 19 #10) dibangun. Tanpa penanda itu, revisi AI dan suntingan Anda akan tampak sama di riwayat. Pola ini mengikuti *review and edit* di LangGraph, di mana nilai dari manusia menggantikan state yang dihasilkan mesin ([LangGraph: interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)).

Untuk video, diff byte tidak berarti apa-apa. Frame.io memakai *version stack*: versi terbaru tampil besar, versi lama bisa dibuka lewat nomor, dan dua versi bisa dibandingkan berdampingan ([Frame.io: versioning](https://help.frame.io/en/articles/9101068-versioning-in-frame-io)). Berkas `preview_*_v2.mp4` yang sudah ada bisa ditampilkan dengan cara yang sama.

### Persetujuan biaya harus terikat ke input yang persis

Gerbang biaya disembunyikan sampai fiturnya ada (PLAN.md bagian 19 #8). Aturan di CLAUDE.md untuk ElevenLabs sudah sejalan dengan praktik terbaik: satu take, sebut biaya dulu, lalu tunggu OK. MPT satu-satunya proyek dengan gerbang uang eksplisit, dan tiga aturannya layak ditambahkan saat #8 dibangun:

- **Kutipan biaya terikat ke akun dan endpoint.** Mengganti endpoint memaksa kutipan dan konfirmasi baru.
- **Kegagalan polling tidak pernah menghapus identitas run berbayar.**
- **Preview TTS dipakai ulang.** Pencocokan durasi narasi hanya memakai preview TTS yang valid dari naskah, provider, suara, dan tempo yang sama, sehingga audio tidak dibayar dua kali ([MPT webui-architecture](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/development/webui-architecture.md)).

Untuk ai.nimate, artinya ada tiga hal:

- Ikat OK biaya ke hash naskah, suara, dan provider.
- Jangan pernah mengulang panggilan berbayar secara otomatis. Simpan remote job ID agar run bisa dipulihkan.
- Pakai ulang audio yang sudah lolos Gerbang Video Preview saat render akhir.

Keputusan di rancangan-web.md untuk mempertahankan Gerbang Video Preview hanya pada pipeline yang render-nya mahal (Rickstyle) juga punya pijakan dari luar. Sebuah ulasan pihak ketiga menyarankan agar generasi beresolusi draf dipisahkan dari render final dan video ditinjau manual sebelum terbit. Sumber itu bernada promosi dan tanpa nama penulis, jadi bobotnya ringan ([ulasan aiidelist](https://aiidelist.com/blog/moneyprinterturbo-review-2026.md)).

## Kegagalan berulang datang dari integrasi pihak ketiga, bukan dari kualitas AI

Thread keluhan terpanjang di semua repo berujung pada integrasi yang tidak dikendalikan maintainer:

- **edge-tts diblokir 403** dari `speech.platform.bing.com`, dan TTS gagal lagi di paket one-click Februari 2026 ([MPT #562](https://github.com/harry0703/MoneyPrinterTurbo/issues/562); [MPT #828](https://github.com/harry0703/MoneyPrinterTurbo/issues/828)).
- MoviePy 2.0 merusak `moviepy.editor` ([MPT #535](https://github.com/harry0703/MoneyPrinterTurbo/issues/535)).
- Login Playwright di RedditVideoMakerBot rusak ([RVMB #2333](https://github.com/elebumm/RedditVideoMakerBot/issues/2333)).
- Profil Firefox untuk Selenium di MoneyPrinterV2 gagal ([MPV2 #90](https://github.com/FujiwaraChoki/MoneyPrinterV2/issues/90)).
- Streamlit mengosongkan formulir saat pindah halaman ([MPT PR #1656](https://github.com/harry0703/MoneyPrinterTurbo/pull/1656); [MPT #644](https://github.com/harry0703/MoneyPrinterTurbo/issues/644)).
- Pada Oktober 2026, MPT masih memakai ulang cache video yang korup tanpa validasi ([MPT #1740](https://github.com/harry0703/MoneyPrinterTurbo/issues/1740)).

Pixelle-Video menuai thread paling sengit karena pengaturan "lokal"-nya tetap memanggil cloud berbayar RunningHub ([Pixelle #127](https://github.com/ATH-MaaS/Pixelle-Video/issues/127); [Pixelle #188](https://github.com/ATH-MaaS/Pixelle-Video/issues/188)). PLAN.md bagian 19 sudah menolak otomasi browser, puluhan provider, dan Redis. Riset ini menambahkan dua larangan: endpoint TTS gratis tak resmi sebagai default, dan jalur berbayar yang tidak terlihat di layar.

Penyakit kedua adalah tumpukan provider. **MPT mendukung sekitar 40 provider dan gateway LLM serta 17 nilai `video_source`**, banyak di antaranya sponsor yang dipromosikan di README ([MPT config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml); [README MPT](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/README-en.md)). Tiga jalur naskah ai.nimate (Claude API, Claude CLI, Gemini) adalah batas yang sehat. Pola konfigurasi MPT yang layak ditiru adalah tombol uji koneksi eksplisit, bukan pengujian otomatis di setiap perubahan ([MPT webui-architecture](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/development/webui-architecture.md)). Tombol "cek koneksi" GPU teman di Konfigurasi sudah mengikuti pola itu.

### Naskah dibentuk oleh kebijakan, bukan oleh model

Pelajaran naskah lebih banyak datang dari aturan platform daripada dari kode. YouTube menggolongkan pembacaan materi yang tidak ditulis kreator, misalnya teks berita, sebagai *reused content*. YouTube juga menolak memonetisasi konten AI dari template generik. Sebaliknya, **seri tetap diperbolehkan asalkan tiap video punya alur cerita atau fokusnya sendiri** ([YouTube Help 1311392](https://support.google.com/youtube/answer/1311392)). Karena itu "cek kemiripan" di posisi #2 PLAN.md bagian 19 sudah tepat. Lengkapi dengan registri topik per channel, seperti `videos.json` di RedditVideoMakerBot yang mencegah thread yang sama dibuat dua kali ([RVMB utils/videos.py](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/utils/videos.py)). Registri ini murah dan langsung berguna bagi tombol + Naskah (AI).

Klarifikasi Juli 2026 menambahkan **persona AI yang tampil sebagai pakar kesehatan, hukum, keuangan, atau politik** ke kategori yang tidak dimonetisasi ([Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)). Kategori ini layak menjadi larangan keras di setiap `pip-<nama>.md`. Untuk keluaran agen, Claude Code menerima `--json-schema` dan menaruh hasilnya di `structured_output`. Field itu absen bila run berakhir tanpa keluaran valid ([Claude Code: headless](https://code.claude.com/docs/en/headless)). Perlakukan absennya sebagai Gagal, bukan sukses yang kosong. Satu kabar baik: naskah dan judul yang dirancang AI tidak wajib diberi label AI di YouTube ([YouTube Help 14328491](https://support.google.com/youtube/answer/14328491)).

### Suara Indonesia butuh provider resmi yang Anda uji sendiri

Kokoro-js, TTS lokal yang dipakai short-video-maker, **hanya mendukung bahasa Inggris** ([README short-video-maker](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)). TTS gratis tak resmi adalah sumber kerusakan nomor satu di seluruh ekosistem. Catatan riset tidak memuat perbandingan kualitas TTS bahasa Indonesia, jadi pilih provider untuk channel Indonesia lewat uji dengar sendiri. Kloning suara Anda sendiri tidak wajib diungkap di YouTube ([YouTube Help 14328491](https://support.google.com/youtube/answer/14328491)). Checklist Gerbang Video Preview sebaiknya memuat cacat yang paling sering disebut pengulas: nama dan akronim salah ucap, footage terduplikasi, subtitle terpotong, dan volume musik ([ulasan aiidelist](https://aiidelist.com/blog/moneyprinterturbo-review-2026.md)).

### Adegan orisinal adalah jawaban atas masalah monetisasi

Generator arus utama memakai rantai kata kunci → klip stok → suara generik. Pengulas mencatat B-roll stok yang nyambung secara visual tetapi keliru secara fakta ([ulasan aiidelist](https://aiidelist.com/blog/moneyprinterturbo-review-2026.md)). Maintainer MPT sendiri menyatakan bahwa label konten sintetis tidak membuat konten massal layak dimonetisasi. Kreator tetap perlu komentar orisinal, editing yang bermakna, dan narasi yang khas ([MPT #1178](https://github.com/harry0703/MoneyPrinterTurbo/issues/1178)). Adegan Blender buatan agen dan komposisi Remotion per video berada di sisi yang benar dari garis itu.

Untuk pipeline Fauna & Flora (Remotion), pola resminya jelas. Kode template ada di `src/`, data per video berupa `timeline.json` di folder per cerita, dan props bisa diberikan sebagai path ke file JSON ([template-prompt-to-video](https://github.com/remotion-dev/template-prompt-to-video); [Remotion: passing props](https://www.remotion.dev/docs/passing-props)). **Render lokal adalah yang termurah per render**, dengan konsekuensi Anda harus membangun sendiri antrean, progres, dan log ([Remotion: compare SSR](https://www.remotion.dev/docs/compare-ssr)). `renderMedia()` mengirim `renderedFrames`, `encodedFrames`, dan `stitchStage` lewat `onProgress`, siap diteruskan ke log proses ([renderMedia()](https://www.remotion.dev/docs/renderer/render-media)). **Free License mencakup individu dan organisasi hingga 3 orang, termasuk render otomatis tanpa batas jumlah** ([Remotion: license FAQ](https://www.remotion.dev/docs/license/faq)). Lambda tidak diperlukan karena menuntut aset ditaruh di URL. short-video-maker menyarankan `CONCURRENCY=1` untuk menghindari kehabisan memori di mesin terbatas ([README short-video-maker](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)).

Untuk gambar dan video generatif (PS2 Sitcom lewat Google AI Studio, atau Higgsfield), claude-faceless meng-commit klip hasil generasi karena piksel model video tidak bisa dibuat ulang secara identik. Proyek itu juga melarang karakter yang sudah dikunci dibuat ulang dari teks ([README claude-faceless](https://github.com/hassancs91/claude-faceless-shorts-creator/blob/HEAD/README.md)). Perlakukan aset berbayar sebagai tak tergantikan: tidak pernah ditimpa dan tidak pernah dihapus otomatis.

## Proses yang mati bersama server adalah titik rapuh terakhir

Sejak 13 Desember, setiap proses menulis log per jalan ke `logs/<waktu>_<jenis>.log`, bisa dibatalkan, dan tampil Terputus bila lognya tidak punya penanda akhir. Itu sudah menutup separuh pelajaran dari sistem yang tahan gangguan. Separuh sisanya belum tertutup. Status job masih hidup di dict `JOBS` di memori, dan stdout agen dibaca server lewat pipe. Saat dimatikan, server sengaja mengirim SIGTERM ke grup proses setiap job. **Mematikan atau me-reload server ikut menghentikan agen Blender yang bisa berjalan hingga tiga jam.**

Sistem yang tahan lama memperlakukan "proses hilang" sebagai hasil tersendiri dan menyimpan state di luar proses:

- **Prefect** membedakan Crashed (terputus oleh sinyal OS) dari Failed (error kode), dan Suspended (prosesnya sudah keluar) dari Paused ([Prefect: states](https://www.prefect.io/docs/v3/concepts/states)).
- **Dagster** tanpa pemantau run bisa meninggalkan run menggantung di status STARTED ([Dagster: run monitoring](https://dagster.io/docs/deployment/execution/run-monitoring)).
- **n8n** memindahkan eksekusi yang sedang menunggu ke database ([n8n: Wait node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.wait/)).

Fitur #1 di PLAN.md bagian 19, proses tahan restart, karena itu tepat sebagai prioritas pertama. Riset menambahkan empat detail konkret:

1. **Tulis sidecar status.** Simpan `logs/<waktu>_<jenis>.json` di samping file log, berisi pid, pgid, detak terakhir, kode keluar, nomor percobaan, dan `session_id`. Tulis secara atomik seperti MPT: file sementara di folder yang sama, `fsync`, lalu `os.replace` ([MPT task_artifacts.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task_artifacts.py)).
2. **Lepaskan proses dari server.** Arahkan keluaran agen langsung ke file log, bukan ke pipe yang harus dibaca server. Jangan membunuh job agen saat server berhenti. Pembungkus kecil di dalam grup proses yang sama menulis status akhirnya sendiri.
3. **Cocokkan ulang saat server menyala.** Bila PID masih hidup, sambungkan lagi ke lognya. Bila sudah mati tanpa status akhir, tandai Terputus dengan tombol "Lanjutkan" dan "Jalankan ulang". Jalankan ulang membuat percobaan baru dan menyimpan log lama, seperti `run_attempt` di GitHub Actions ([GitHub REST: workflow runs](https://docs.github.com/en/rest/actions/workflow-runs)).
4. **Pisahkan batas waktu.** Saat ini batas tiga jam agen menghasilkan pesan "Dibatalkan: lebih dari 3 jam" tetapi berakhir sebagai Gagal. Label tersendiri, "Melebihi batas waktu", memisahkan tiga kasus: Anda yang menekan batal, kode yang error, dan waktu yang habis.

Lima status yang ada (Berjalan, Selesai, Gagal, Dibatalkan, Terputus) sudah cukup. Karena satu video hanya boleh punya satu proses berjalan, status antre tidak diperlukan. Prefect memisahkan tipe status yang menggerakkan logika dari nama yang ditampilkan ([Prefect: states](https://www.prefect.io/docs/v3/concepts/states)). ai.nimate sudah memisahkan status gerbang (Periksa ulang, Disetujui) dari status proses, sesuai pembagian kosakata Kitsu dan Flamenco ([Kitsu, mirror](https://www.mintlify.com/cgwire/kitsu/features/tasks); [Flamenco: jobs dan tasks](https://flamenco.blender.org/usage/jobs-tasks-commands/)).

### Agen Claude CLI butuh SIGINT dulu dan sesi yang disimpan

Agen Blender sekarang dijalankan dengan `--output-format stream-json --no-session-persistence`. Opsi kedua membuat "Lanjutkan" di fitur #1 mustahil. Claude Code hanya bisa me-resume sesi yang transkripnya disimpan, lewat `claude -p --resume <session-id>`. Transkrip itu disimpan 30 hari secara default, dalam format internal yang berubah antarversi ([Claude Code: sessions](https://code.claude.com/docs/en/sessions)). Untuk job agen, hapus `--no-session-persistence`, ambil `session_id` dari event awal, dan simpan baris stream-json mentah ke `logs/<waktu>_blend.jsonl` sebagai salinan sendiri. Pesan `result` di stream itu juga memuat biaya berjalan, dan mode `json` memuat `total_cost_usd` ([Claude Code: headless](https://code.claude.com/docs/en/headless)). Biaya per video untuk fitur #8 jadi tersedia tanpa usaha tambahan.

Tombol Batalkan sekarang mengirim SIGTERM ke grup proses lalu SIGKILL lima detik kemudian. Menurut dokumentasi, **SIGTERM membuat Claude Code keluar dengan kode 143 tanpa merekam hasil giliran yang sedang berjalan**. SIGINT mengakhiri giliran dengan bersih ([Claude Code: headless](https://code.claude.com/docs/en/headless)). Untuk job agen, kirim SIGINT dulu, lalu SIGTERM, baru SIGKILL. Ada dua jebakan lain:

- `claude -p` secara default menghentikan pekerjaan latar setelah 10 menit menunggu dalam keadaan idle.
- Dua proses yang me-resume sesi yang sama bisa kehilangan pesan. Gunakan `--fork-session` bila "Lanjutkan" dan "Jalankan ulang" bisa terjadi bersamaan ([Claude Code: headless](https://code.claude.com/docs/en/headless); [Claude Code: sessions](https://code.claude.com/docs/en/sessions)).

### Polling dua detik sudah benar, asal progresnya jujur

Halaman video yang memperbarui log tiap 2 detik sejalan dengan MPT, proyek terbesar di bidang ini, yang memakai polling satu detik ([MPT panel.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/webui/features/generation/panel.py)). SSE tidak diperlukan. Di HTTP/1.1, browser membatasi **6 koneksi SSE per domain untuk semua tab sekaligus** ([MDN: server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)).

Yang masih bisa dipinjam adalah bentuk tampilan log. GitHub Actions mengelompokkan log per langkah lengkap dengan durasinya dan membuka langkah yang gagal secara otomatis ([GitHub: workflow run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)). Penanda `== mulai` dan `== selesai` yang sudah ada bisa diperluas menjadi penanda per langkah, meniru `::group::` di GitHub ([GitHub: workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)). Log agen tiga jam bisa membesar. Flamenco hanya mengirim **2.048 byte terakhir** dalam endpoint tail-nya ([Flamenco task_logs.go](https://projects.blender.org/studio/flamenco/src/branch/main/internal/manager/task_logs/task_logs.go)), dan pola itu cukup untuk polling. Untuk progres, ikuti aturan MPT: jangan mengarang persentase dari provider ([MPT progress.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/webui/features/generation/progress.py)). Tampilkan bar progres hanya bila ada penyebut nyata, misalnya frame Remotion atau chunk Blender. Selain itu, cukup waktu berlalu dan baris log terakhir.

### Laptop teman: layanan GPU dan paket render dulu, Flamenco nanti

Preview kini dirender di GPU teman lewat Tailscale, sedangkan paket render penuh (#14) disembunyikan dan masih dijalankan dari terminal. Secara teknis Flamenco cocok sebagai alternatif; versi stabil terbarunya 3.9.3 (23 Juli 2026). Tetapi Flamenco lebih berat daripada kebutuhan Anda ([Flamenco CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)). Ia mengasumsikan shared storage yang langsung terlihat oleh semua worker. **Ia secara eksplisit tidak mendukung Syncthing, Dropbox, Google Drive, maupun OneDrive** ([Flamenco: shared storage](https://flamenco.blender.org/usage/shared-storage/)). Di Windows ia tidak menerima path UNC, jadi share harus dipetakan ke huruf drive ([Flamenco CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)). Lewat Tailscale, Anda perlu:

- Samba di PC Linux
- variabel two-way untuk path Linux dan Windows
- Shaman dimatikan
- `manager_url` yang diisi manual, karena auto-discovery memakai UPnP/SSDP ([Flamenco FAQ](https://flamenco.blender.org/faq/); [Flamenco: two-way variables](https://flamenco.blender.org/usage/variables/multi-platform/))

Apakah SSDP bisa menembus Tailscale belum terverifikasi. SMB di koneksi rumah teman juga berisiko lambat.

Argumen terkuat untuk Flamenco datang dari penulisnya sendiri, lewat talk SIGGRAPH 2025 berjudul "Please Don't Write a New Render Farm" ([talks.stuvel.eu](https://talks.stuvel.eu/2025-08-siggraph/index-siggraph-2025-flamenco.html)). Flamenco memberi gratis *soft-fail*, blocklist worker setelah tiga kegagalan, requeue hanya untuk task yang belum selesai, dan log per task ([Flamenco: failure handling](https://flamenco.blender.org/usage/failure-handling/)). Keputusannya: **pertahankan layanan GPU dan paket render selama hanya ada satu laptop, tetapi salin model status Flamenco.** Artinya rentang frame per chunk, status per chunk, dan log per chunk, yang dilaporkan layanan laptop ke dashboard. Inferensi dari catatan rancangan-web.md bahwa render di laptop tidak ikut batal: layanan laptop sebaiknya juga punya endpoint batal sendiri. Pindah ke Flamenco bila mesin render kedua bergabung, atau bila Anda mulai menulis ulang retry dan blocklist.

Paket render yang tahan gangguan memakai fitur Blender sendiri. Manual Blender menggambarkan "render farm primitif": matikan Overwrite dan nyalakan Placeholders, sehingga render ulang melewati frame yang sudah ada ([Blender: output properties](https://docs.blender.org/manual/en/latest/render/output/properties/output.html)). Urutan argumen CLI penting: file .blend dulu, lalu `-o`, lalu `-a`. `--render-output` yang ditulis sebelum .blend akan tertimpa saat file dimuat ([Blender: command line arguments](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html)). Pack Resources tidak bisa mengemas video Sequence Editor atau Movie Clip, jadi gunakan image sequence ([Blender: packed data](https://docs.blender.org/manual/en/latest/files/blend/packed_data.html)). Placeholder 0 byte yang tertinggal setelah crash harus dihapus sebelum render ulang. Ini inferensi dari cara kerja mekanismenya; Flamenco sendiri mematikan placeholder dan mengandalkan requeue per task ([simple_blender_render.js](https://projects.blender.org/studio/flamenco/src/branch/main/internal/manager/job_compilers/scripts/simple_blender_render.js)).

Alternatif lain gugur. SheepIt mengirim file proyek ke mesin orang lain ([GameDev.tv](https://blog.gamedev.tv/using-sheepit-render-farm/)). B-Renderon tidak punya fungsi jaringan ([B-Renderon FAQ](https://superhivemarket.com/products/b-renderon/faq)). Deadline 10 masuk mode pemeliharaan sejak 7 November 2025 ([Digital Production](https://digitalproduction.com/2025/10/23/deadline-10-enters-maintenance-mode-for-studios/)).

## Desember 2026: YouTube terbuka, TikTok terkunci, iklan Shorts menjauh

| Platform | Batas dan syarat API (Des 2026) | Label AI | Implikasi untuk ai.nimate |
|---|---|---|---|
| YouTube | `videos.insert` = 1 unit dari bucket unggah khusus; default 100 unggahan/hari/proyek; proyek tak terverifikasi tidak lagi dipaksa privat sejak 2 Nov 2026; batas harian per channel tidak dipublikasikan ([videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert)) | `status.containsSyntheticMedia` | Publisher pertama (#3) |
| TikTok | Klien tak teraudit hanya bisa posting privat, untuk ≤5 pengguna/24 jam; ~15 post/hari/kreator dibagi semua aplikasi; 6 request/menit/token; persetujuan eksplisit di setiap unggahan ([Content Sharing Guidelines](https://developers.tiktok.com/doc/content-sharing-guidelines)) | `is_aigc` | Draf/inbox atau unggah manual; tanpa audit |
| Instagram | 100 post API per 24 jam (halaman yang sama juga menyebut 50); akun profesional tertaut ke Page; ada Trial Reels ([Instagram content publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing)) | `is_ai_generated` | Setelah YouTube stabil (#6) |
| Facebook | Hanya Page; 30 reel/Page/24 jam; durasi 3–90 detik; jadwal >10 menit hingga 29 hari ([Facebook Reels](https://developers.facebook.com/docs/video-api/guides/reels-publishing)) | `is_ai_generated` | Short di atas 90 detik tidak bisa di-cross-post |

YouTube berubah paling drastis. Biaya unggah turun dari sekitar 1.600 unit ke sekitar 100 unit pada 4 Desember 2025. Sejak 1 Juni 2026, unggahan dihitung di bucket kuotanya sendiri. Lalu pada 2 November 2026, **video dari proyek yang belum diverifikasi tidak lagi dibatasi ke privat**, membalik kebijakan Juli 2020 ([YouTube Data API revision history](https://developers.google.com/youtube/v3/revision_history)). Angka 1.600 unit masih beredar di banyak blog tetapi sudah usang. PLAN.md bagian 0 sudah memakai angka yang baru. Riwayat revisi yang sama mencatat dua tambahan yang berguna. `videos.batchGetStats` (sejak 3 Juni 2026) mengambil statistik publik seharga 1 unit dari bucket sendiri. `thumbnails.set` kini bisa memasang thumbnail kustom untuk Shorts (sejak 3 November 2026).

PLAN.md #3 menyebut publisher YouTube "butuh OAuth dan login dashboard". Ada satu nuansa (inferensi). Login dibutuhkan untuk akses dari HP (#11), bukan oleh API YouTube. Selama dashboard hanya mendengarkan `127.0.0.1`, token OAuth bisa diperlakukan seperti kunci API di `keys.json` bermode 600. Publisher pertama tidak harus menunggu login.

**TikTok tetap pintu yang tertutup.** Pedomannya mewajibkan beberapa hal di setiap unggahan: dropdown privasi tanpa nilai default, pratinjau konten, persetujuan eksplisit pengguna, dan tanpa watermark tambahan dari aplikasi. Klien yang terbatas untuk penggunaan internal atau pribadi tidak diterima ([TikTok Content Sharing Guidelines](https://developers.tiktok.com/doc/content-sharing-guidelines)). Saran "ajukan audit TikTok sejak awal" yang masih tercantum di PLAN.md bagian 6 dan bagian 11 hampir pasti sia-sia untuk alat pribadi. Hapus saja. Alur upload ke inbox/draf membiarkan Anda menyelesaikan posting di aplikasi TikTok ([TikTok: get started](https://developers.tiktok.com/doc/content-posting-api-get-started)), dan alur itu sekaligus mempertahankan manusia di dalam proses.

### Kebijakan YouTube menghukum pola, dan iklan Shorts butuh 10 juta views

Pada 15 Juli 2025, YouTube mengganti nama "repetitious content" menjadi **"inauthentic content"**, dengan hukuman di tingkat channel: monetisasi bisa dicabut untuk seluruh channel ([YouTube Help 1311392](https://support.google.com/youtube/answer/1311392)). Klarifikasi Juli 2026 membagi konten yang tidak dimonetisasi menjadi tiga: konten generik atau repetitif, konten yang tidak memuaskan (misalnya potongan klip AI tanpa alur cerita), dan persona AI yang tampil sebagai pakar ([Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)). Laporan sekunder menyebut YouTube menghentikan **16 channel (~35 juta subscriber, 4,7 miliar views) pada Januari 2026**. Laporan yang sama menyebut pola di sekitar 30 unggahan terakhir bisa mendemonetisasi seluruh channel. Klaim 30 unggahan itu tidak tercantum di teks kebijakan resmi ([The Next Web](https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage)).

Tekanan ekonominya lebih berat lagi. **Mulai 1 Februari 2027, bagi hasil iklan Shorts hanya untuk kreator dengan 10 juta qualified Shorts views dalam 90 hari terakhir**, kira-kira 111 ribu per hari. Channel di bawah ambang tetap di YPP, dan long-form tetap menghasilkan. Pendaftar baru butuh 8.000 jam tonton dalam 365 hari atau 20 juta Shorts views dalam 90 hari ([YouTube Official Blog](https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/)). Sumber-sumber masih bertentangan soal syarat 1.000 subscriber ([vidIQ](https://vidiq.com/blog/post/youtube-partner-program-changes-2027/)). Views publik kini dihitung sejak video mulai diputar dan sejak November 2026 termasuk co-view. Monetisasi tetap memakai engaged views ([revision history](https://developers.google.com/youtube/v3/revision_history)), jadi `viewCount` bukan angka yang menghasilkan uang.

Ada dua kabar baik. Label AI tidak mengurangi jangkauan maupun kelayakan monetisasi, dan konten yang jelas tidak realistis, seperti animasi, tidak wajib diberi label ([YouTube Help 14328491](https://support.google.com/youtube/answer/14328491)). Implikasinya untuk roadmap: iklan Shorts bukan model bisnis. Halaman Penghasilan (#12) cukup berupa catatan per sumber: afiliasi, sponsor, program platform lain, dan long-form. RPM audiens berbahasa Indonesia tidak ditemukan sumbernya dalam riset ini.

### Ambil model data Postiz, bukan perangkat lunaknya

Postiz (AGPL, ~43,7 ribu bintang) punya model data publik yang paling jelas. **Integration** adalah satu akun yang terhubung, dengan token, flag kesehatan (`refreshNeeded`, `disabled`, `inBetweenSteps`), dan slot waktu. **Post** punya state `QUEUE`/`PUBLISHED`/`ERROR`/`DRAFT`, plus `group` untuk cross-post, `releaseURL`, dan `error` ([skema Prisma Postiz](https://github.com/gitroomhq/postiz-app/blob/main/libraries/nestjs-libraries/src/database/prisma/schema.prisma)). Postiz memakai zona waktu browser dan tidak punya zona waktu per akun ([Postiz: time slots](https://docs.postiz.com/general/channels/time-slots)). Itu jebakan bila jam terbit 18:00 WIB untuk channel Indonesia harus berdampingan dengan channel Inggris yang menyasar zona waktu lain. Simpan zona waktu IANA per channel, dan sisipkan state `APPROVED` di antara DRAFT dan QUEUE. Menjalankan Postiz sendiri berarti menjalankan Next.js, NestJS, PostgreSQL, dan Temporal ([Postiz GitHub](https://github.com/gitroomhq/postiz-app)), terlalu berat untuk satu orang.

Maintainer MPT pernah merumuskan celah yang sama. Artefak ada di folder task, tetapi tidak ada tempat untuk mencatat platform, akun, atau status terbitnya. Usulan publish board SQLite dengan sinkronisasi add-only dari folder tidak pernah di-merge ([MPT PR #1656](https://github.com/harry0703/MoneyPrinterTurbo/pull/1656)). Rencana PLAN.md bagian 15 sudah sesuai dengan itu: SQLite baru masuk saat jadwal, metrik, dan biaya dibuat. Tambahkan satu hal: URL dan status terbit per platform juga ditulis ke `pipeline.json` video, supaya folder yang diarsipkan tetap membawa riwayat lengkapnya.

Keandalan unggah adalah keluhan utama alat komersial. Satu uji vendor mencatat **kegagalan auto-posting sekitar 17%** ([Crepal](https://crepal.ai/blog/aivideo/faceless-video-review/)), dan pengguna Opus Clip melaporkan posting gagal serta akun yang terputus ([eesel](https://www.eesel.ai/blog/opusclip-reviews)). Jadi batasi percobaan ulang, lalu tandai "butuh perhatian". Hitung sendiri batas harian Meta, karena Meta memang meminta aplikasi menegakkannya sendiri ([Facebook Reels](https://developers.facebook.com/docs/video-api/guides/reels-publishing)).

### Ukur engaged views terhadap baseline channel, bukan views mentah

YouTube Studio mendefinisikan **engaged views** sebagai tontonan yang melewati detik-detik awal tanpa loop. **Stayed to watch** adalah persentase penonton yang bertahan melewati detik-detik awal itu. Rata-rata persentase ditonton dihitung dari engaged views ([YouTube Help: content performance](https://support.google.com/youtube/answer/12220281)). Analytics API menyediakan `engagedViews`, `averageViewPercentage`, `subscribersGained`, dan `estimatedRevenue`, tetapi tidak ada metrik swipe-away di halaman metriknya ([YouTube Analytics metrics](https://developers.google.com/youtube/analytics/metrics)). YouTube tidak menerbitkan benchmark resmi untuk Shorts.

Riset vendor yang sifatnya arah menyarankan penilaian pada 48 jam terhadap video channel sendiri di umur yang sama. Median 60,8% views hari ke-7 sudah masuk dalam 48 jam ([OverseerOS](https://www.overseeros.com/blog/the-48-hour-youtube-test)). Penilaian berikutnya pada hari ke-7, dan penilaian akhir pada hari ke-28 ([OutlierKit](https://outlierkit.com/resources/youtube-video-slow-start/)). Rencana #7 di PLAN.md (hari 1, 3, 7, 28, dibandingkan dengan median channel di umur yang sama) sudah sejalan. Tambahkan `age_hours` di setiap snapshot. Ambil views publik lewat `batchGetStats` yang murah, dan tarik metrik Analytics yang lebih lambat sekali sehari. Alat komersial nyaris tidak menyediakan analitik; AutoShorts dan Faceless.video tidak menyebutnya sama sekali ([AutoShorts](https://autoshorts.ai/); [Faceless.video](https://faceless.video/)). Metrik analitik TikTok dan Instagram belum diriset.

## Satu channel adalah satu seri, dan struktur barunya sudah setara studio

Alat komersial mengorganisasi semuanya di sekitar **seri**: satu niche, satu feed, satu frekuensi. AutoShorts menjual paket berdasarkan frekuensi dengan satu seri per paket, dari $19/bulan (3× seminggu) hingga $69/bulan (2× sehari) ([AutoShorts](https://autoshorts.ai/)). Faceless.video mengatur seberapa sering video terbit, bukan jam pastinya ([Faceless.video](https://faceless.video/)). Revid menyarankan satu worker per niche atau per channel, dengan satu video per hari dan tanpa gerbang persetujuan yang dideskripsikan ([dokumen Revid](https://www.revid.ai/llm/revid-ai-publishing-and-automation.md)). Pengguna AutoShorts (3,4/5 dari 14 ulasan) mengeluhkan naskah lemah dan repetitif, sambil memuji keteraturan posting ([Trustpilot AutoShorts](https://www.trustpilot.com/review/autoshorts.ai)). Prinsip ai.nimate, satu channel = satu tema = satu bahasa = satu salinan pipeline, sudah sejalan dengan model seri. Rencana 4 video/minggu dan maksimal 1/hari untuk Rickstyle ID lebih aman daripada paket "2× sehari" yang dijual vendor.

Untuk template, model Argo cocok: template dirujuk, lalu argumen per instans digabung di atasnya ([Argo: workflow templates](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/)). ai.nimate sudah menyimpan versi lama di `versi/vN/`, memberi tanda "Versi baru" di channel, dan menampilkan perbedaannya. Ada dua penyempurnaan kecil:

- **Tambahkan sidik template di `asal.json`.** Saat ini isinya hanya `{"template", "versi"}`. Dengan sidik, perubahan diam-diam tanpa naik versi juga terdeteksi.
- **Catat versi dan sidik template di setiap video.** Pengaturan video lama jadi selalu bisa direkonstruksi, jaminan yang dokumentasi Argo sendiri biarkan tidak jelas.

Daftar `gerbang` di `alur.json` juga bisa diperluas dengan berkas yang dicakup sidiknya per gerbang, misalnya `{"id": "naskah", "inputs": ["script.txt", "facts.md"]}`. Dengan begitu cakupan sidik menjadi data, bukan kode adapter. JSON tetap pilihan yang tepat karena pustaka standar Python tidak bisa membaca YAML. Contoh `config.yaml` di PLAN.md bagian 8 adalah sisa rencana awal.

Penanganan kunci API ai.nimate sudah melampaui praktik open-source. Semua proyek yang diperiksa menyimpan kunci sebagai teks biasa di file konfigurasi di akar repo, dan tidak ada yang memakai keyring OS. MPT kini bahkan menolak kredensial di dalam manifest proyek ([MPT video-projects.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/video-projects.md)). `keys.json` bermode 600 di luar repo, yang tidak pernah dikirim balik ke browser, sudah memenuhi pelajaran itu.

### Mana yang layak dibangun dan mana yang bloat

| Keputusan | Fitur | Status di ai.nimate | Alasan utama |
|---|---|---|---|
| Pertahankan | Tiga gerbang berurutan, persetujuan terikat sidik, Periksa ulang + diff, riwayat, Tolak wajib alasan | Sudah ada | Celah yang belum diisi proyek open-source mana pun |
| Pertahankan | Log per proses, Batalkan, Terputus, polling 2 detik | Sudah ada | Setara MPT tanpa beban Redis |
| Pertahankan | Kunci di `keys.json` 600; server hanya `127.0.0.1` + header POST | Sudah ada | Lebih ketat daripada semua proyek yang diperiksa |
| Bangun pertama | Proses tahan restart, ditambah SIGINT dulu untuk agen, sesi Claude disimpan, label "Melebihi batas waktu" | PLAN 19 #1 (detail baru) | Satu-satunya state yang masih hilang saat restart |
| Bangun berikutnya | Cek kemiripan dan registri topik per channel | PLAN 19 #2 (registri: baru) | Pertahanan terhadap hukuman tingkat channel |
| Bangun berikutnya | Publisher YouTube + label AI per video, tanpa menunggu login | PLAN 19 #3, #15 | Sejak Nov 2026 murah dan tanpa audit |
| Bangun berikutnya | Metrik 1/3/7/28 hari terhadap median channel, dengan `age_hours` | PLAN 19 #7 | Satu-satunya umpan balik yang jujur |
| Bangun berikutnya | Gerbang biaya terikat hash input; tanpa retry otomatis untuk panggilan berbayar | PLAN 19 #8 (detail baru) | Pola MPT yang terbukti |
| Tambahkan ke daftar | "Setujui dengan catatan", "Buang + alasan", field `by` dan versi di riwayat, penanda penulis naskah | Belum tercatat | Membedakan revisi AI dari suntingan manusia |
| Tambahkan ke daftar | Sidik template di `asal.json` dan versi template per video | Belum tercatat | Pengaturan video lama bisa direkonstruksi |
| Opsional | IG/FB Reels; TikTok lewat draf/inbox; Penghasilan sebagai catatan per sumber; paket render laptop | PLAN 19 #6, #12, #14 | Manfaat sekunder |
| Tinggalkan | Otomasi browser, puluhan provider, Redis, posting massal | Sudah ditolak di PLAN 19 | Sumber keluhan terbesar di MPT dan lainnya |
| Tinggalkan | Audit TikTok, Flamenco (selama satu worker), Lambda, SheepIt, Deadline, self-host Postiz/Mixpost | Audit masih di PLAN bagian 6 dan 11 | Biaya operasi melebihi manfaat untuk satu orang |
| Turunkan | Riset & Analisis sebagai pemindai tren | PLAN 19 #13 | Pemantauan channel viral adalah fitur jualan vendor; cukup catatan ide manual ke bank ide |

### Struktur folder: kode di git, media di luar git

Praktik studio dan batas hosting Git menunjuk ke arah yang sama. Blender Studio menaruh file kerja di repo dan memakai folder shared untuk konten yang tidak disimpan di Git. **Nomor versi hanya dipasang pada render dan ekspor, bukan pada file kerja, karena file kerja sudah punya riwayat di Git** ([Blender Studio: naming conventions](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/intro.md); [Blender Studio: shared folder](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/shared-folder-structure.md)). Prism memisahkan konfigurasi pipeline, dokumen manajemen, dan data produksi ke area tingkat atas yang berbeda ([Prism: folder structure](https://prism-pipeline.com/docs/latest/general/folderStructure/)). AYON menyusun setiap path dari *root* yang diatur per platform ([AYON: project anatomy](https://help.ayon.app/en/articles/3815114)). GitHub memberi peringatan untuk file di atas 50 MiB dan memblokir file di atas 100 MiB. Repo idealnya di bawah 1 GB, dan Git bukan alat backup ([GitHub: large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)).

Struktur 13 Desember (PLAN.md bagian 14) sudah memenuhi semua prinsip itu:

- `docs/` terbagi ke `rencana/`, `referensi/`, `riset/`, dan `catatan/`, mirip pembagian Prism.
- `.gitignore` mengecualikan media, `/rickstyle/` (repo terpisah), `/archives/`, dan `channels/*/videos/`.
- `ANIMATE_ROOT` berperan sebagai root ala AYON.
- Aturan `_v2` di CLAUDE.md sudah setara dengan aturan versi Blender Studio.

Ada tiga sisa pekerjaan. Pertama, `*.blend` diabaikan secara global, jadi bila pipeline non-Rickstyle kelak butuh template `.blend` kecil, tambahkan pengecualian `!pipelines/**/*.blend`. Kedua, semua yang diabaikan git (`channels/*/videos/`, media di `rickstyle/projects/`, `archives/`) butuh backup terpisah; strategi backup belum diriset. Ketiga, folder video perlu beberapa berkas baru agar fitur #1, #3, #7, dan #8 punya tempat. Usulannya, dengan nama lama dipertahankan dan tambahan ditandai:

```text
<video>/                                   # channels/<slug>/videos/<yyyymmdd>-<slug>/ untuk video baru
├── script.txt  facts.md
├── script_versi/                          # naskah lama
│   └── <waktu>.json                       # BARU: author human|agent, sumber (edit|tulis ulang AI), sidik
├── video.json                             # BARU: template + versi + sidik, bahasa, keputusan label AI
├── pipeline.json                          # gerbang + riwayat (+ BARU: by, versi; URL dan status terbit per platform)
├── logs/
│   ├── <waktu>_<jenis>.log                # sudah ada; tidak pernah ditimpa
│   ├── <waktu>_<jenis>.json               # BARU: pid, pgid, detak, kode keluar, percobaan, session_id
│   └── <waktu>_blend.jsonl                # BARU: stream-json mentah agen Claude (sumber biaya per run)
├── assets/                                # BARU: audio TTS, gambar/klip generatif berbayar: jangan dihapus
├── preview/   (Rickstyle: blender/, gpu_renders/)   # preview_*_v2.mp4
└── rendered/*.mp4                         # video akhir; versi baru diberi akhiran _v2
```

Prefiks tanggal `<yyyymmdd>-<slug>` untuk video baru di `channels/<slug>/videos/` membuat folder bisa diurutkan menurut waktu, seperti format `YYYYMMDD_HHMMSS_xxxx` di Pixelle ([Pixelle os_util.py](https://github.com/ATH-MaaS/Pixelle-Video/blob/HEAD/pixelle_video/utils/os_util.py)). Video Rickstyle lama tidak perlu dipindah atau diganti namanya, karena `folder_video` sudah menangani lokasinya. Ekspor lama tidak dipangkas otomatis; MPT pun sengaja tidak melakukannya ([MPT video-projects.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/video-projects.md)). Bila SQLite masuk untuk jadwal, metrik, dan biaya sesuai PLAN.md bagian 15, perlakukan database itu sebagai data yang wajib dibackup. Snapshot metrik tidak bisa ditarik ulang pada umur video yang sama, jadi tidak bisa dibangun ulang dari folder.

## Kesimpulan

Alat yang berusaha "mencetak uang" sepenuhnya otomatis kalah di dua front sekaligus: integrasi yang rapuh dan kebijakan platform. Sepanjang 2026, aturan tiga platform besar justru bergerak ke arah yang menjadi fondasi ai.nimate. TikTok mewajibkan pratinjau dan persetujuan per unggahan. YouTube mendemonetisasi seluruh channel karena pola template dan membuat label AI tidak merugikan. Meta meminta aplikasi menegakkan batasnya sendiri. Jadi gerbang manusia bukan beban, melainkan lapisan kepatuhan produk ini. Karena tidak ada proyek open-source yang menyimpan catatan persetujuan per tahap, riwayat keputusan beserta alasannya adalah aset unik ai.nimate. Aset ini makin bernilai bila dibedakan siapa penulisnya (manusia atau agen) dan alasan buang ikut tersimpan. Dengan begitu riwayat itu bisa menjadi bahan pelajaran untuk naskah berikutnya, sesuatu yang tidak bisa dibeli dari vendor mana pun.

Urutan di PLAN.md bagian 19 (proses tahan restart, cek kemiripan, publisher YouTube) lebih tepat daripada tabel milestone di bagian 11. Tabel itu masih menjadwalkan publisher tiga platform dan audit TikTok untuk akhir Desember. Sebaiknya tabel milestone diselaraskan dengan bagian 19. Karena iklan Shorts terkunci di 10 juta views per 90 hari, ukur keberhasilan dari engaged views terhadap baseline channel dan dari pendapatan non-iklan. Kadens baru dinaikkan bila data 28 hari konsisten di atas baseline. Beberapa hal masih belum diketahui dan perlu diuji langsung: RPM audiens berbahasa Indonesia, kualitas TTS bahasa Indonesia antarprovider, performa SMB lewat Tailscale ke laptop teman, API analitik TikTok dan Instagram, dan ambang kemiripan yang memicu penegakan YouTube. YouTube tidak pernah memublikasikan ambang itu, jadi batas aman tetap harus dijaga konservatif.
