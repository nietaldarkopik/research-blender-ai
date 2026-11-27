# Hasil: 2026-11-19_rem-cakram-berlubang
1. Judul: Lubang di Cakram Rem Motor Ternyata Bukan Hiasan
2. Topik/format: kenapa cakram rem motor berlubang. Format 0J "Proses & Cara Kerja", kerangka Format A (Rantai Bangun) + I (cutaway skematik hidraulik). Rantai: roda harus berhenti -> cakram baja + kampas -> jari lemah -> minyak rem/prinsip Pascal (piston kecil -> besar) -> panas -> gas & air terjebak, kampas melayang -> lubang sebagai jalan keluar + lebih ringan. Sumber ide: riset sendiri (tidak ada ide aktif bertema proses di ide_saya/ide_otomatis). Skor 0A 7/10 (bukti viral 0: tidak dicek, tanpa bukti gambar).
   Kalimat 1 dipilih: "Lubang di cakram rem motormu ternyata bukan hiasan." (3 kandidat di naskah.md)
3. Engine: Blender 5.2.3 di PC pengguna (EEVEE 8 sampel, 60 % res, 2 proses blender -b paralel via worker.py, ±60 menit). Compose ffmpeg di PC (zoom-punch + kilat di 3 momen jepit, overlay hook + caption).
4. Kalimat narasi: 11
5. Shot: 11 (1 kalimat = 1 shot, kamera per shot di CAMS build_shots.py; aset roda/cakram/kaliper dipakai ulang lintas shot)
6. TTS: ClipWize TTS (suara server default, bahasa Indonesia), WAV per kalimat, hening dipangkas, atempo 1,15x
7. Durasi: audio/video 42,31 dtk, 1269 frame, 30 fps, 1080x1920 H.264+AAC
8. Render: selesai 1269/1269 frame (0 frame kosong, blackdetect 0)
9. Audio mixing: voice + drone pad tanpa melodi/piano (-22 dB vs narasi) + SFX (whoosh tiap cut, hit+gesekan saat jepit, desis hidraulik, desis panas, fizz gas, pop label), rumus mix() pipeline.py, final -14 LUFS
10. Subtitle: subtitle.srt + caption burned-in (highlight kata kunci) + teks kinetik 3D
11. Thumbnail: thumbnail.jpg (close-up cakram + kaliper, teks "LUBANG INI BUKAN HIASAN!") + cover ClipWize template 13 (dibuat 1x); thumbnail_status=uploaded
12. Import ClipWize: clip 2289
13. Publish: post 4892, status published (akun 10 Ternyata Begini), 2026-11-19T06:00:06Z
14. URL: https://www.youtube.com/shorts/kxCEHc2SKVg
15. Bahasa: default id; localizations en + ms dikirim bersama upload
16. Kendala: boolean lubang cakram awalnya gagal (cutter di ruang dunia, cakram diputar) -> diperbaiki; skematik hidraulik horizontal terpotong di frame 9:16 -> dibuat vertikal; kalimat 1 ±2,9 dtk (target <= 2 dtk tidak tercapai); shot 8-9 sedikit terlalu terang. Gaya: toon + tinta inverted-hull, tanpa tokoh manusia (hanya jari kartun). Manfaat pendinginan dari lubang sengaja tidak diklaim (sumber tidak sepakat). Video ke-5 hari ini (batas harian 5 tercapai).
   Sumber: HyperPhysics Pascal's Principle (daftar sumber_referensi), SlashGear Drilled vs Slotted Rotors, BikeLeague Motorcycle disc brake.
## QC hook
suara pertama 0 dtk; durasi 42,31 dtk; gerak 0-2 dtk 0,0314; LULUS. Contact sheet: qc/sheet.jpg.
