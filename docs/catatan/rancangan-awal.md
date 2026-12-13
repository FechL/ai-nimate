Rancangan:
    PAGE UTAMA:
    - DASHBOARD UMUM dimana dashboard pada umumnya
    - PIPELINE:
        - PIPELINE merupakan template alur kerja otomasi sebuah sistem dari pembuatan ide hingga upload ke PLATFORM
        - PIPELINE bisa lebih dari 1 dan user bisa membuat PIPELINE
        - Alur PIPELINE disetting menggunkan suatu konfig alur, dimana konfig alur seperti STARTER, PROSES, PEMERIKSAAN
        - PIPELINE mempunyai style tersendiri yang tertulis di pip-[nama_pipeline].md, dimana terdiri dari tema ide, style naskah, style animasi, style suara, dll
        - STARTER
            - STARTER merupakan tahapan awal untuk mencari ide dari tema, kemudian riset dan cek fakta, setelah itu dikembangkan menjadi naskah.
            - Batas maksimal naskah yang draf itu 10 tiap CHANNEL, berarti jika  10 hari CHANNEL tidak ada naskah yang dijadikan konten maka hari ke-11 jangan generate naskah (angka 10 ini juga bisa disetting)
            - Setelah naskah jadi, user validasi dan jika lolos maka lanjut ke PROSES (ini terjadi di workspace CHANNEL)
            - STARTER bisa dikustom seperti tema ide apa, style naskah apa, dimana tertulis di instruksi pip-[nama_pipeline].md
        - PROSES: 
            - PROSES merupakan dimana sistem membuat storyboard dan produksi
            - Style video juga dari [nama_pipeline].md
            - PIPELINE mempunya macam2 bentuk PROSES seperti menggunakan Elevenlabs, Higgsfield, Gambar per frame, Blender lokal, Vast.ai
            - Setelah video jadi, sistem memeriksa video apakah layak. Kemudian jika pass maka lanjut ke validasi manusia sebelum publish
    - CHANNEL:
        - CHANNEL merupakan workspace dimana setiap CHANNEL ter attach sebuah template PIPELINE
        - CHANNEL bisa lebih dari 1 dan user bisa membuat CHANNEL
        - PIPELINE di CHANNEL itu bisa dikustom sendiri dari alur dan style. Kustomnya tidak mempengaruhi perubahan template (hanya PIPELINE yang ada di CHANNEL itu)
        - CHANNEL mempunyai opsi untuk upload di PLATFORM mana dan akun PLATFORM yang mana
        - CHANNEL punya dashboard untuk monitoringm, memantau video yang terupload, penghasilan, dll
        - CHANNEL punya PUBLISHER dimana menjadwal video itu diupload kapan
        - Monitoring yaitu aksi user untuk memvalidasi naskah dan video
        - Monitoring juga bisa melihat status, error, metrik
        - PLATFORM
            - PLATFORM adalah media sosial sebagai tempat untuk publish video dan menghasilkan pendapatan dari video

    - PENGHASILAN: penghasilan seluruh CHANNEL (ini nanti aja untuk pengembangan lanjut)

    - KONFIGURASI: konfig2 yang dibutuhkan seperti API key, dll

PAGE TAMBAHAN (nanti untu pengembangan lanjut):
- RISET & ANALYSIS: untuk analisis konten2 yang viral itu apa aja

Sebelum eksekusi anda pahami dulu dari rancangan gambaran website ini. Ini merupakan tambahan dari PLAN.md untuk gambaran website. Coba anda perbaiki kalimat rancangang saya dan anda bisa cek kesalahan dan anda bisa improve lagi dari rancangan itu. Pokok jangan eksekusi dulu
