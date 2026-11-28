# SevnWorld Legendary Heroes: Brief Desain Druid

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
