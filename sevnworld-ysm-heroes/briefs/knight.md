# SevnWorld Legendary Heroes: Brief Desain Knight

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
