# SevnWorld: Kepulauan Legenda

> *Berlayar dari dermaga kecil sampai menjadi legenda di tujuh pulau.*

Ini dokumen arah modpack. Isinya tujuan modpack, apa yang disajikan ke pemain, dan aturan untuk menilai mod baru: masuk atau tidak.

## Tujuan

SevnWorld adalah modpack **petualangan bahari co-op** untuk 2 sampai 8 teman di satu server. Setiap sesi main punya alasan untuk berlayar ke tempat baru, pulang membawa sesuatu, dan perlahan membangun nama di dunia ini.

Tiga hal yang harus dirasakan pemain:

1. **"Aku ingin tahu apa yang ada di pulau seberang."** Dunianya kepulauan (Tectonic + Terralith). Di laut lepas ada jalan, desa, dan struktur, dan cara berpindah antar pulau adalah dengan berlayar.
2. **"Karakterku punya identitas."** Pemain memilih satu dari 7 hero legenda. Setiap hero punya gaya bertarung, kemampuan khusus, dan set equipment yang dikumpulkan lewat perjalanan.
3. **"Dunia ini hidup."** Ada penduduk desa MCA yang bisa diajak bicara, menikah, dan berdagang. Ada musim, hewan liar, naga, dan kota besar yang layak dikunjungi.

**Yang bukan tujuan:** modpack teknologi berat (Create hadir untuk kapal dan mesin, bukan pabrik raksasa), horor, survival hardcore, atau kumpulan mod sebanyak-banyaknya.

## Hidangan

Disajikan seperti menu makan malam: pembuka, lima hidangan utama, pelengkap, penutup, dan dapur di balik layar.

### Pembuka: hari pertama di dermaga
- **Pilih tempat mulai** (MCA Destiny), lalu tiba di pelabuhan.
- **Kit pelaut**: perahu, Explorer's Compass, Nature's Compass, roti, dan emerald.
- **Jurnal Pelaut** (Patchouli) berisi panduan dan quest bertahap.
- **Pilih hero legenda** dari 7 pilihan.
- **Peta Diorama** untuk melihat pulau-pulau di sekitar.

### Hidangan utama

| # | Hidangan | Rasanya | Mod inti |
|---|---|---|---|
| 1 | **Pelayaran** | Kapal kayu, kereta tarik, kapal selam, pesawat Create, dan waystone sebagai titik pulang | Small Ships, AstikorCarts, Create + Aeronautics + Deep Seas, Waystones |
| 2 | **Legenda Hero** | 7 kelas, pasif, set bonus dan Resonance, kemampuan senjata, hadiah milestone, upgrade di Forge, Codex | SevnWorld Legendary Heroes, Better Combat, Combat Roll, Shield n Parry |
| 3 | **Desa yang Hidup** | Penduduk desa dengan nama dan cerita, desa yang dirombak, kota besar, jalan antar desa | MCA, CTOV, Luki's Grand Capitals, RoadWeaver |
| 4 | **Alam Liar & Naga** | Musim, hewan baru, buaya, pohon raksasa, sungai yang mengalir, naga yang bisa dijinakkan | Serene Seasons, Naturalist, Animal Garden, Tan's Huge Trees, StreamsReflowing, Book of Dragons, Wyrmroost |
| 5 | **Dapur & Ladang** | Bertani mengikuti musim dan memasak langsung di dunia | Farmer's Delight, Hands-On Delight, AppleSkin |

### Pelengkap: biar nyaman
Tas dan penyimpanan (Sophisticated Backpacks/Storage), Carry On, Gravestone, Comforts, Jade, JEI, Inventory Profiles Next, Mouse Tweaks, Crafting Tweaks, Easy Anvils, Veinminer, Ping Wheel, dan Double Doors.

### Penutup: tujuan jangka panjang
- **Set legendary lengkap**, lalu naik ke **Transcendent** di Legendary Forge.
- Mengalahkan **Elder Guardian, Wither, dan Ender Dragon** untuk melengkapi hadiah perjalanan.
- Menjelajah **The Abyss**, dimensi laut dalam dari Create Deep Seas, dengan kapal selam.
- Menjinakkan dan menunggangi naga.
- Membangun kota pelabuhan sendiri yang terhubung dengan jalan dan waystone.

### Bumbu khas
**Nihongo Craft**: setiap aksi pemain ditampilkan dalam bahasa Jepang (kanji, furigana, arti). Ini tidak wajib dipelajari, tapi ada di setiap sesi. Mod ini harus selalu ada.

### Dapur: di balik layar
Mod yang tidak terlihat tapi menjaga semuanya tetap lancar.
- **Performa:** Sodium, Iris, Lithium, ModernFix, FerriteCore, EntityCulling, ImmediatelyFast, Noisium, Voxy (melalui Roxy).
- **Library:** Architectury, Balm, Collective, dan lain-lain.

## Aturan menambah mod

Mod baru boleh masuk kalau menjawab **ya** pada salah satu pertanyaan ini dan **tidak** pada semua tanda bahaya.

**Masuk kalau:**
- Memperkuat salah satu dari 5 hidangan utama.
- Memberi alasan baru untuk berlayar atau mengunjungi pulau lain.
- Menghilangkan kerepotan tanpa menghilangkan tantangan.

**Tanda bahaya:**
- Menambah sistem progres kedua yang bersaing dengan Legenda Hero, misalnya sistem kelas, skill tree, atau spell lain. Epic Fight, Iron's Spells, dan Ars Nouveau dulu pernah terpasang dan sekarang sudah dicopot; jangan dikembalikan tanpa alasan kuat.
- Mengganti sistem yang sudah ada: desa ketiga, minimap kedua, vein miner kedua, atau sistem combat lain.
- Senjata api atau teknologi modern (TaCZ, Superb Warfare) yang merusak nuansa bahari-fantasi.
- Sangat berat di performa tapi hanya kosmetik.

## Catatan teknis

- **Versi:** Minecraft 1.21.1, NeoForge 21.1.x, Java 21.
- **Mod buatan sendiri:** `sevnworld_heroes` dan `sevnworld-onboarding`. Source-nya ada di repo ini.
- **Model karakter:** Yes Steve Model, dengan starter `sevn_*` per hero (lihat `sevnworld-ysm-heroes/briefs/`).
- **Hal yang perlu diawasi:**
  - CTOV dan Luki's Grand Capitals sama-sama mengubah desa. Saat ini keduanya dipertahankan: CTOV untuk desa pantai dan variasi, Luki untuk kota besar.
  - Voxy adalah build Fabric untuk 1.21.11 yang dijalankan melalui Roxy. Kalau ada crash saat render jarak jauh, ini yang pertama dicurigai.
  - Punchy (animasi first person) bisa bertumpuk dengan animasi first person Better Combat.
  - Physics Mod berat di CPU. Kalau server tersendat, kecilkan setting-nya.
