# SevnWorld Legendary Heroes: Brief Desain 7 Hero

Dokumen ini lengkap dan bisa dipakai sendiri. Isinya brief untuk mendesain karakter dan model **Yes Steve Model (YSM)** ketujuh hero di modpack SevnWorld (Minecraft 1.21.1, NeoForge). Tema dunianya kepulauan bahari: pelabuhan, kapal, desa pantai, dan naga.

## Cara pakai dokumen ini
- Satu hero dikerjakan per sesi. Bagian **Aturan teknis YSM** berlaku untuk semua hero.
- Starter tiap model sudah ada dan sudah terbaca di game: `config/yes_steve_model/custom/sevn_<hero>/`. Isinya kerangka Steve, animasi main/tac, dan tekstur placeholder 64x64 yang sudah diwarnai dengan palet hero. Buka folder itu di YSM editor, lalu ubah armor dan senjatanya. Jangan memulai dari nol.
- Palet setiap hero ada di bawah, dan juga tersedia sebagai `sevnworld-ysm-heroes/<hero>/palette.png`.

## Aturan teknis YSM (wajib)
- Format: `ysm.json` spec 2, geometry Bedrock 1.12.0. File yang dipakai: `models/main.json` (third person), `models/arm.json` (tangan first person), `animations/main.animation.json`, `animations/tac.animation.json`, dan `textures/*.png`.
- **Jangan rename atau hapus bone wajib.** Animasi YSM dan kompatibilitas dengan mod lain (TaC, Carry On, elytra) bergantung pada nama bone ini. Bone tambahan seperti armor atau jubah dipasang sebagai **anak** dari bone wajib.
- Skala tubuh tetap 1 (sama dengan Steve) supaya hitbox dan armor vanilla tidak aneh.
- Kalau tekstur diperbesar (misalnya 128x128), perbarui `texture_width` dan `texture_height` di geometry.
- `arm.json` harus ikut diubah supaya tangan first person cocok dengan armor.
- Varian tekstur disimpan di `textures/` dan didaftarkan di `ysm.json` pada `files.player.texture`.
- Animasi bawaan yang harus tetap jalan: idle, walk, run, sneak, sneaking, jump, fly, swim_stand, ride, ride_pig, boat, sit, sleep, attacked. Animasi tambahan seperti pose ability boleh dibuat sebagai extra.
- Senjata dipegang lewat `RightHandLocator`. Untuk menampilkan senjata atau perlengkapan di punggung, pakai `BackpackLocator`.

Bone wajib:
```
Root
MAllBody
AllBody
UpBody
UpperBody
RightWaistLocator
AllHead
MHead
Head
Hat
Face
Eyes
Eyelid
RightEyelid
RightEyelidBase
RightPupil
RightEyesDot
LeftEyelid
LeftEyelidBase
LeftPupil
LeftEyesDot
LeftEyebrow
RightEyebrow
Jacket
cape
Arm
RightArm
RightSleeve
RightForeArm
rightForeSleeve
RightHand
RightHandLocator
BladeLocator
RightItem
LeftArm
LeftSleeve
LeftForeArm
LeftHand
LeftHandLocator
SheathLocator
LeftWaistLocator
LeftForeSleeve
LeftItem
ElytraLocator
RifleLocator
PistolLocator
LeftShoulderLocator
RightShoulderLocator
BackpackLocator
DownBody
LeftLeg
LeftLowerPants
LeftLowerLeg
LeftPants
LeftFoot
RightLeg
RightLowerPants
RightLowerLeg
RightPants
RightFoot
molang
```

## Konsistensi antar hero
- Ketujuhnya satu dunia: *legendary* bernuansa bahari. Aksen tali kapal, jangkar, kompas, sisik naga, atau kerang boleh dipakai sesuai karakter.
- Setiap hero punya satu warna **Primary** yang sama persis dengan warna item armornya di game. Warna ini wajib dominan.
- Armor di model harus terbaca sebagai 4 bagian terpisah (helm, chestplate, leggings, boots), karena di game set ini dikumpulkan satu per satu.
- Ada 4 tier upgrade: Legendary, Awakened, Ascended, Transcendent. Kalau sempat, buat varian tekstur yang makin megah per tier, misalnya Transcendent dengan aksen bercahaya.

---

## Knight - Penjaga Sumpah

YSM model id: `sevn_knight`  (folder `config/yes_steve_model/custom/sevn_knight/`)
Hero id di mod: `sevnworld_heroes:knight`


### Identitas gameplay (agar desain cocok)
- **Peran:** Tank garis depan. Visual: berat, kokoh, protektif.
- **Bonus pasif:** +8% Armor
- **Senjata khas:** Oathblade (pedang)
- **Bonus set:** 2: +2 toughness · 3: +2 armor · 4: +4 max HP
- **Resonance** (4 bagian, senjata khas, dan hero yang sama): +10% armor, cooldown -25%
- **Kemampuan senjata** (tombol N): Bulwark: Absorption II + Resistance, mendorong musuh sekitar

### Konsep
Ksatria pelabuhan yang bersumpah menjaga kepulauan. Pelat baja terang, tabard biru tua, aksen emas, jubah merah anggur. Postur tegak, bahu lebar.

**Siluet:** Pauldron bulat besar, helm dengan visor celah, jubah pendek sampai lutut, perisai bundar di punggung (opsional).

### Palet
(lihat juga `sevnworld-ysm-heroes/knight/palette.png`)

| Peran | Hex |
|---|---|
| Primary | `#B8C4D6` |
| Dark | `#2B3A55` |
| Trim/Metal | `#D4AF37` |
| Accent | `#7A1F2B` |

### Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:knight_helmet` | Helm visor bertepi emas, jambul merah kecil di puncak |
| Chestplate | `sevnworld_heroes:knight_chestplate` | Pelat dada + tabard biru dengan lambang jangkar emas |
| Leggings | `sevnworld_heroes:knight_leggings` | Cuisse baja, rok rantai pendek |
| Boots | `sevnworld_heroes:knight_boots` | Sabaton baja, ujung runcing |
| Senjata | `sevnworld_heroes:knight_sword` | **Oathblade**: Pedang panjang satu tangan, crossguard emas berbentuk jangkar, bilah lurus terang |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

### Animasi
Idle siaga dengan pedang diturunkan; jalan mantap; extra: hormat pedang ke dada, tancapkan pedang ke tanah.

### Varian tekstur (opsional, seperti dark_knight)
- Steel Oath (default)
- Black Tide (baja gelap + perak)
- Crimson Banner (merah + emas)

#### Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu

---

## Mage - Pembaca Arus

YSM model id: `sevn_mage`  (folder `config/yes_steve_model/custom/sevn_mage/`)
Hero id di mod: `sevnworld_heroes:mage`


### Identitas gameplay (agar desain cocok)
- **Peran:** Penyihir jarak jauh. Visual: jubah, rune bercahaya, efek sinar ungu.
- **Bonus pasif:** +8% magic damage
- **Senjata khas:** Arcane Staff (tongkat)
- **Bonus set:** 2: +5% magic · 3: +3% speed · 4: +10% magic
- **Resonance** (4 bagian, senjata khas, dan hero yang sama): +10% magic, cooldown -30%
- **Kemampuan senjata** (tombol N): Arcane Bolt: sinar sihir ungu 24 blok

### Konsep
Penyihir yang membaca arus laut dan bintang. Jubah ungu panjang, bordir perak, rune cyan bercahaya.

**Siluet:** Topi/tudung runcing, kerah tinggi, jubah menjuntai sampai kaki (pakai bone terpisah agar bisa berayun), buku rantai di pinggang.

### Palet
(lihat juga `sevnworld-ysm-heroes/mage/palette.png`)

| Peran | Hex |
|---|---|
| Primary | `#6A4FC9` |
| Dark | `#241A4A` |
| Trim/Metal | `#C9D1E6` |
| Accent | `#5FE1F2` |

### Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:mage_helmet` | Tudung runcing dengan pinggiran perak, mata rune di dahi |
| Chestplate | `sevnworld_heroes:mage_chestplate` | Jubah atas + selempang rune, bahu kain berlapis |
| Leggings | `sevnworld_heroes:mage_leggings` | Rok jubah panjang terbelah depan |
| Boots | `sevnworld_heroes:mage_boots` | Sepatu kain lancip, gelang perak |
| Senjata | `sevnworld_heroes:mage_staff` | **Arcane Staff**: Tongkat kayu gelap, puncak kristal cyan melayang di dalam cincin perak |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

### Animasi
Idle melayang ringan (naik-turun 0.5px), partikel/kristal berputar; extra: memutar tongkat, membaca buku.

### Varian tekstur (opsional, seperti dark_knight)
- Tide Arcanist (default)
- Starfall (biru malam + emas)
- Void (hitam + magenta)

#### Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu

---

## Rogue - Bayangan Dermaga

YSM model id: `sevn_rogue`  (folder `config/yes_steve_model/custom/sevn_rogue/`)
Hero id di mod: `sevnworld_heroes:rogue`


### Identitas gameplay (agar desain cocok)
- **Peran:** Pembunuh lincah. Visual: ramping, tudung, ringan, siluet tajam.
- **Bonus pasif:** +5% kecepatan gerak
- **Senjata khas:** Shadowfang (belati)
- **Bonus set:** 2: +5% attack speed · 3: +5% speed · 4: +8% damage
- **Resonance** (4 bagian, senjata khas, dan hero yang sama): +10% attack speed, cooldown -25%
- **Kemampuan senjata** (tombol N): Shadowstep: melesat lalu tak terlihat 3 detik, asap hitam

### Konsep
Pencuri dermaga yang bergerak di malam hari. Kulit gelap berlapis, syal penutup wajah, aksen teal.

**Siluet:** Tudung + masker setengah wajah, banyak sabuk dan kantong, syal panjang yang berkibar.

### Palet
(lihat juga `sevnworld-ysm-heroes/rogue/palette.png`)

| Peran | Hex |
|---|---|
| Primary | `#3A3F4A` |
| Dark | `#16181D` |
| Trim/Metal | `#6B4A33` |
| Accent | `#2FA39A` |

### Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:rogue_helmet` | Tudung + masker kain, mata terlihat |
| Chestplate | `sevnworld_heroes:rogue_chestplate` | Rompi kulit berlapis, tali silang, pisau lempar di dada |
| Leggings | `sevnworld_heroes:rogue_leggings` | Celana ketat + pelindung paha kulit |
| Boots | `sevnworld_heroes:rogue_boots` | Sepatu lembut tanpa suara, tali sampai betis |
| Senjata | `sevnworld_heroes:rogue_dagger` | **Shadowfang**: Belati melengkung pendek, bilah gelap dengan garis teal |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

### Animasi
Idle membungkuk siaga, berat badan ke depan; lari lebih rendah; extra: memutar belati di jari.

### Varian tekstur (opsional, seperti dark_knight)
- Night Dock (default)
- Sand Viper (krem + coklat)
- Blood Moon (hitam + merah)

#### Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu

---

## Ranger - Pembaca Angin

YSM model id: `sevn_ranger`  (folder `config/yes_steve_model/custom/sevn_ranger/`)
Hero id di mod: `sevnworld_heroes:ranger`


### Identitas gameplay (agar desain cocok)
- **Peran:** Pemanah hutan. Visual: kulit dan kain, quiver di punggung, bow.
- **Bonus pasif:** +8% ranged damage
- **Senjata khas:** Windstring (busur)
- **Bonus set:** 2: +5% ranged · 3: +4% speed · 4: +10% ranged
- **Resonance** (4 bagian, senjata khas, dan hero yang sama): +10% ranged, cooldown -25%
- **Kemampuan senjata** (tombol N): Volley: 5 panah kritis berbentuk kipas

### Konsep
Pemburu hutan pulau. Jubah hijau berkerudung, kulit coklat, bulu burung laut putih.

**Siluet:** Kerudung + jubah bahu, quiver di punggung (bone terpisah di BackpackLocator), sarung tangan panahan.

### Palet
(lihat juga `sevnworld-ysm-heroes/ranger/palette.png`)

| Peran | Hex |
|---|---|
| Primary | `#4F7A3A` |
| Dark | `#6E4B2A` |
| Trim/Metal | `#A3B86C` |
| Accent | `#EDE6D6` |

### Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:ranger_helmet` | Kerudung hijau dengan bulu putih |
| Chestplate | `sevnworld_heroes:ranger_chestplate` | Tunik kulit + jubah bahu, tali quiver |
| Leggings | `sevnworld_heroes:ranger_leggings` | Celana kain + pelindung lutut kulit |
| Boots | `sevnworld_heroes:ranger_boots` | Sepatu bot kulit tinggi dengan tali |
| Senjata | `sevnworld_heroes:ranger_bow` | **Windstring**: Busur panjang kayu terang, ujung dihiasi bulu, tali hijau pucat |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

### Animasi
Idle santai dengan busur di tangan kiri; extra: memeriksa anak panah, memandang jauh dengan tangan di dahi.

### Varian tekstur (opsional, seperti dark_knight)
- Greenwood (default)
- Autumn (oranye + coklat)
- Snowfield (putih + abu)

#### Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu

---

## Paladin - Cahaya Fajar

YSM model id: `sevn_paladin`  (folder `config/yes_steve_model/custom/sevn_paladin/`)
Hero id di mod: `sevnworld_heroes:paladin`


### Identitas gameplay (agar desain cocok)
- **Peran:** Ksatria suci. Visual: putih-emas, halo atau sinar matahari, palu.
- **Bonus pasif:** +5% efektivitas heal
- **Senjata khas:** Dawnhammer (palu)
- **Bonus set:** 2: +5% healing · 3: +2 armor · 4: +4 max HP
- **Resonance** (4 bagian, senjata khas, dan hero yang sama): +10% healing, +2 toughness, cooldown -25%
- **Kemampuan senjata** (tombol N): Consecration: cincin cahaya, heal sekutu, membakar undead

### Konsep
Ksatria suci matahari terbit. Pelat putih-emas, kain biru kerajaan, motif matahari.

**Siluet:** Halo/mahkota sinar kecil di helm, pauldron bersayap, jubah panjang biru, palu besar dua tangan.

### Palet
(lihat juga `sevnworld-ysm-heroes/paladin/palette.png`)

| Peran | Hex |
|---|---|
| Primary | `#E8C25A` |
| Dark | `#F4F1E8` |
| Trim/Metal | `#2E5AA8` |
| Accent | `#F29E38` |

### Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:paladin_helmet` | Helm tertutup dengan sinar matahari di dahi |
| Chestplate | `sevnworld_heroes:paladin_chestplate` | Pelat putih bertepi emas, lambang matahari di dada |
| Leggings | `sevnworld_heroes:paladin_leggings` | Pelat paha + kain biru panjang |
| Boots | `sevnworld_heroes:paladin_boots` | Sabaton emas |
| Senjata | `sevnworld_heroes:paladin_hammer` | **Dawnhammer**: Palu perang besar, kepala emas bermotif matahari, gagang panjang dibalut kain biru |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

### Animasi
Idle palu bertumpu di bahu; extra: berlutut berdoa, mengangkat palu ke langit.

### Varian tekstur (opsional, seperti dark_knight)
- Dawn (default)
- Dusk (ungu + emas)
- Silverlight (perak + biru es)

#### Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu

---

## Berserker - Amarah Utara

YSM model id: `sevn_berserker`  (folder `config/yes_steve_model/custom/sevn_berserker/`)
Hero id di mod: `sevnworld_heroes:berserker`


### Identitas gameplay (agar desain cocok)
- **Peran:** Petarung buas. Visual: bulu, kulit, bekas luka, kapak besar.
- **Bonus pasif:** +8% melee damage
- **Senjata khas:** Bloodreaver (kapak dua tangan)
- **Bonus set:** 2: +5% damage · 3: +5% attack speed · 4: +8% damage
- **Resonance** (4 bagian, senjata khas, dan hero yang sama): +10% damage, cooldown -25%
- **Kemampuan senjata** (tombol N): Bloodrage: korbankan 2 hati untuk Strength/Speed/Haste, raungan

### Konsep
Pejuang buas dari pulau utara. Bulu tebal, besi kasar, cat perang merah, tulang sebagai hiasan.

**Siluet:** Bahu berbulu besar, helm bertanduk, lengan terbuka berbalut perban, kapak ganda besar.

### Palet
(lihat juga `sevnworld-ysm-heroes/berserker/palette.png`)

| Peran | Hex |
|---|---|
| Primary | `#A8322D` |
| Dark | `#5A3B26` |
| Trim/Metal | `#6F7378` |
| Accent | `#E3D9C3` |

### Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:berserker_helmet` | Helm besi bertanduk, setengah wajah terbuka |
| Chestplate | `sevnworld_heroes:berserker_chestplate` | Mantel bulu bahu + pelat besi kasar, lengan terbuka |
| Leggings | `sevnworld_heroes:berserker_leggings` | Celana kulit + rok bulu |
| Boots | `sevnworld_heroes:berserker_boots` | Sepatu berbalut bulu dan tali |
| Senjata | `sevnworld_heroes:berserker_axe` | **Bloodreaver**: Kapak bermata ganda besar, besi gelap dengan noda merah, gagang dibalut kulit |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

### Animasi
Idle napas berat (dada naik-turun), bahu membungkuk; extra: memukul dada, mengaum.

### Varian tekstur (opsional, seperti dark_knight)
- Bloodreaver (default)
- Frostborn (biru es + putih)
- Ashen (abu + oranye bara)

#### Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu

---

## Druid - Penjaga Akar

YSM model id: `sevn_druid`  (folder `config/yes_steve_model/custom/sevn_druid/`)
Hero id di mod: `sevnworld_heroes:druid`


### Identitas gameplay (agar desain cocok)
- **Peran:** Penjaga alam. Visual: kayu, daun, lumut, bunga, organik.
- **Bonus pasif:** +5% efektivitas regenerasi
- **Senjata khas:** Rootwood Staff (tongkat kayu)
- **Bonus set:** 2: +5% regen · 3: +4 max HP · 4: +10% regen
- **Resonance** (4 bagian, senjata khas, dan hero yang sama): +15% regen, +5% healing, cooldown -30%
- **Kemampuan senjata** (tombol N): Entangle: akar menjerat musuh, Regeneration II ke sekutu

### Konsep
Penjaga alam liar pulau. Jubah daun dan kulit kayu, tanaman merambat, bunga merah muda yang mekar.

**Siluet:** Mahkota ranting/tanduk rusa kayu, jubah daun berlapis, tongkat berliku dengan bunga di puncak.

### Palet
(lihat juga `sevnworld-ysm-heroes/druid/palette.png`)

| Peran | Hex |
|---|---|
| Primary | `#7FB069` |
| Dark | `#5B4632` |
| Trim/Metal | `#2F4F2F` |
| Accent | `#E59AB8` |

### Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:druid_helmet` | Mahkota ranting dengan daun dan bunga kecil |
| Chestplate | `sevnworld_heroes:druid_chestplate` | Jubah daun berlapis + pelindung kulit kayu |
| Leggings | `sevnworld_heroes:druid_leggings` | Rok daun panjang, sulur di pinggang |
| Boots | `sevnworld_heroes:druid_boots` | Kaki berbalut akar dan lumut |
| Senjata | `sevnworld_heroes:druid_staff` | **Rootwood Staff**: Tongkat kayu berliku, puncak bercabang memegang bunga merah muda bercahaya |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

### Animasi
Idle tenang dengan daun berayun (bone terpisah); extra: menanam benih, memanggil burung.

### Varian tekstur (opsional, seperti dark_knight)
- Spring (default)
- Autumn (oranye + merah)
- Mire (hijau rawa + ungu)

#### Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu

---
