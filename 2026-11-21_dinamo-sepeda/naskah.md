# Naskah — Dinamo Sepeda: Lampu Menyala Tanpa Baterai
Tanggal: 2026-11-21 | Format: 0J "Proses & Cara Kerja", kerangka A (Rantai Bangun) + I (Cutaway) | Engine: Blender PC
Sumber ide: ide_otomatis.txt (blok "Dinamo Sepeda"). Dipilih di atas blok Shockbreaker/Radiator karena 2 video Blender terakhir (rem cakram, CVT) sudah bertema motor — aturan 0J "variasikan kategori" (kategori: listrik).

## Saringan 0A
Kedekatan 2 (sepeda ontel berdinamo akrab di Indonesia) | Paradoks 2 ("menyala tanpa baterai") | Belum basi 1 | Visual dramatis 2 (lampu menyala dari roda berputar, cutaway magnet) | Bukti viral 1 (sinyal lemah: video "how bicycle dynamo works" umum dicari; tidak ada bukti gambar run ini) = **8/10**

## Kandidat kalimat 1
1. "Lampu sepeda ini menyala tanpa satu baterai pun." — kejutan 2, jelas 2, pendek 2 → DIPILIH (paradoks langsung, visual frame 0 = lampu menyala terang).
2. "Roda sepeda ini ternyata pembangkit listrik." — kejutan 2, jelas 1, pendek 2 (memakai "ternyata" terlalu awal).
3. "Tanpa baterai, tanpa kabel colokan, lampu ini tetap menyala." — kejutan 2, jelas 2, pendek 1.

## Rantai masalah → part
| Shot | Masalah | Part / solusi | Alasan bentuk |
|---|---|---|---|
| 2 | lampu butuh listrik, sepeda hanya punya putaran roda | — | — |
| 3-4 | bagaimana putaran jadi listrik | magnet berputar di tengah kumparan tembaga (hukum Faraday) | kumparan banyak lilitan → tegangan lebih besar; kumparan diam, magnet yang diputar poros |
| 5-7 | roda berputar terlalu pelan | roller kecil di ujung dinamo menempel ke dinding ban | diameter kecil → laju keliling sama, putaran puluhan kali lebih banyak (≈ jari-jari ban / jari-jari roller) |
| 8 | roller bisa selip (terutama basah) | permukaan bergerigi | menggigit karet ban |
| 9 | dinamo menambah beban kayuhan | dinamo diayunkan menjauh dari ban (dilepas) saat siang | engsel/pegas pada braket |
| 10-11 | terang bergantung kecepatan; berhenti = padam | — | listrik dibangkitkan, bukan disimpan |

Penyederhanaan di animasi: magnet multi-kutub & kumparan digambar skematis (tanpa inti besi/cakar kutub); kecepatan putar roller pada shot biasa diperlambat agar tidak terlihat "berputar mundur" di 30 fps; rasio sebenarnya ditunjukkan di shot 7 (gerak lambat).

## Sumber
- HyperPhysics (daftar sumber_referensi.md): Faraday's Law — http://hyperphysics.phy-astr.gsu.edu/hbase/electric/farlaw.html (perubahan fluks magnet pada kumparan memunculkan tegangan; sebanding jumlah lilitan & laju perubahan)
- HyperPhysics: AC Motors and Generators — http://hyperphysics.phy-astr.gsu.edu/hbase/magnetic/motorac.html (keluaran generator bolak-balik/sinusoidal)
- Sheldon Brown, "Generators for bicycle lighting" — https://www.sheldonbrown.com/generators.html (roller bersandar di dinding ban, poros memutar magnet, kumparan diam, diayunkan menjauh untuk dimatikan, umumnya 3 watt, makin cepat makin besar daya, bisa selip saat hujan)
- Wikipedia "Bottle dynamo" — https://en.wikipedia.org/wiki/Bottle_dynamo (roller di dinding ban, sebenarnya magneto AC, bisa dilepas, selip di kondisi basah, menambah hambatan)

## Naskah final (11 kalimat = 11 shot)
1. Lampu sepeda ini menyala tanpa satu baterai pun.
2. Masalahnya, lampu butuh listrik, sepeda cuma punya putaran roda.
3. Kuncinya, magnet yang bergerak di dekat kumparan kawat memunculkan listrik.
4. Maka di dalam dinamo, magnet berputar di tengah kumparan tembaga.
5. Tapi roda sepeda berputar terlalu pelan untuk memutar magnet itu.
6. Solusinya, roda kecil di ujung dinamo ditempelkan ke dinding ban.
7. Karena jauh lebih kecil, roda itu berputar puluhan kali lebih cepat dari ban.
8. Permukaannya bergerigi, supaya menggigit ban dan tidak selip.
9. Siang hari, dinamo cukup diayunkan menjauh, agar kayuhan ringan.
10. Makin cepat kamu mengayuh, makin terang lampunya.
11. Ternyata begini, saat sepeda berhenti, lampunya padam, karena listriknya lahir dari roda, bukan baterai.
