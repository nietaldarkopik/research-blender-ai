# Hasil: 2026-11-21_dinamo-sepeda
1. Judul: Lampu Sepeda Menyala Tanpa Baterai, Kok Bisa?
2. Topik/format: cara kerja dinamo botol sepeda. Format 0J "Proses & Cara Kerja", kerangka A (Rantai Bangun) + I (cutaway dinamo). Rantai: lampu butuh listrik, sepeda hanya punya putaran -> magnet bergerak di kumparan = listrik (Faraday) -> magnet berputar di tengah kumparan tembaga diam -> roda terlalu pelan -> roller kecil di dinding ban (puluhan kali lebih cepat) -> selip -> permukaan bergerigi -> beban kayuh -> diayunkan menjauh saat siang -> makin cepat makin terang -> berhenti = padam (loop ke hook).
   Sumber ide: ide_otomatis.txt blok "Dinamo Sepeda" (ditandai #). Blok Shockbreaker/Radiator dilewati sementara agar kategori bervariasi (2 video Blender terakhir = motor). Bukti viral: sinyal lemah, tidak ada bukti gambar run ini. Skor 0A: 8/10.
   Kalimat 1 (dipilih dari 3 kandidat, lihat naskah.md): "Lampu sepeda ini menyala tanpa satu baterai pun."
3. Engine: Blender 5.2.3 di PC pengguna (EEVEE 8 sampel, 60 % res, 2 worker blender -b, ±95 menit; lampu per set di-hide per shot). Compose ffmpeg di PC (zoom-punch 3 momen, overlay hook + caption).
4. Kalimat narasi: 11
5. Shot: 11 (1 kalimat = 1 shot; set: sepeda malam/siang, demo magnet-kumparan, cutaway dinamo; aset roda/dinamo/lampu dipakai ulang shot 1,2,5-11)
6. TTS: ClipWize TTS (suara server default, Bahasa Indonesia), WAV per kalimat, hening dipangkas, atempo 1,15x. Naskah pertama 50,9 dtk dipadatkan jadi 108 kata.
7. Durasi: audio/video 48,41 dtk, 1452 frame, 30 fps, 1080x1920 H.264+AAC
8. Render: 1452/1452 frame (0 frame kosong, blackdetect 0). Preview 2 putaran: berkas cahaya lampu terlihat walau mati (diperbaiki: alpha dikunci ke emisi), tata letak demo Faraday & cutaway dirapikan, label macro diganti HUD.
9. Audio mixing: voice + drone pad tanpa melodi/piano (-22 dB) + SFX (whoosh tiap cut, dengung dinamo mengikuti kecepatan roda, klik roller menempel, decit selip, zap listrik, pop label), final -14 LUFS
10. Subtitle: subtitle.srt + caption burned-in (highlight kata kunci) + label 3D kinetik
11. Thumbnail: thumbnail.jpg ("TANPA BATERAI, KOK MENYALA?") + cover ClipWize template 13 (dibuat 1x). thumbnail_status: uploaded
12. Import ClipWize: clip 2291
13. Publish: post 4894, status published, akun 10 Ternyata Begini, 2026-11-21 09:44 UTC
14. URL: https://www.youtube.com/shorts/4S-RkbmilX0
15. Bahasa: default id; localizations en + ms di metadata.json (dikirim saat impor)
16. Kendala: render lebih lambat dari perkiraan (beberapa potongan 25 frame timeout, diselesaikan watchdog di percobaan ke-2). Penyederhanaan: magnet multi-kutub & kumparan skematis tanpa inti besi; roller pada shot biasa diputar lebih lambat dari rasio nyata agar tidak terlihat mundur di 30 fps (rasio nyata di shot 7 gerak lambat).
   Sumber: HyperPhysics Faraday's Law & AC Generators; Sheldon Brown "Generators for bicycle lighting"; Wikipedia "Bottle dynamo".
Gaya visual: toon 3D + tinta inverted-hull (pola cartoon-style-butut), tanpa karakter manusia.
## QC hook
suara pertama 0 dtk; durasi 48,41 dtk; gerak 0-2 dtk 0,0294; LULUS. Contact sheet: qc/sheet.jpg, qc/final_check.jpg.
