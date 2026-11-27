# SevnWorld Legendary Heroes - paket data model YSM

Tujuh starter model YSM sudah dibuat dan langsung terbaca di game:

| Hero | Folder model | Brief |
|---|---|---|
| Knight | `config/yes_steve_model/custom/sevn_knight/` | [knight/BRIEF.md](knight/BRIEF.md) |
| Mage | `config/yes_steve_model/custom/sevn_mage/` | [mage/BRIEF.md](mage/BRIEF.md) |
| Rogue | `config/yes_steve_model/custom/sevn_rogue/` | [rogue/BRIEF.md](rogue/BRIEF.md) |
| Ranger | `config/yes_steve_model/custom/sevn_ranger/` | [ranger/BRIEF.md](ranger/BRIEF.md) |
| Paladin | `config/yes_steve_model/custom/sevn_paladin/` | [paladin/BRIEF.md](paladin/BRIEF.md) |
| Berserker | `config/yes_steve_model/custom/sevn_berserker/` | [berserker/BRIEF.md](berserker/BRIEF.md) |
| Druid | `config/yes_steve_model/custom/sevn_druid/` | [druid/BRIEF.md](druid/BRIEF.md) |

Setiap starter = kerangka Steve bawaan YSM (CC 0) + animasi main/tac + tekstur placeholder yang diwarnai
dengan palet hero. Buka foldernya di YSM editor, lalu bentuk armor & senjata sesuai BRIEF.md.

## Bone wajib (jangan rename/hapus)
YSM menggerakkan model lewat nama bone ini; animasi bawaan dan kompatibilitas mod (TaC, Carry On,
elytra, dll.) bergantung padanya. Tambahkan bone baru sebagai anak dari bone ini.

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

Locator penting:
- `RightHandLocator` / `LeftHandLocator`: posisi item di tangan (senjata hero)
- `BackpackLocator`: quiver Ranger, perisai Knight, buku Mage
- `ElytraLocator`, `RifleLocator`, `PistolLocator`, `SheathLocator`, `*WaistLocator`, `*ShoulderLocator`

## Aturan konsistensi antar hero
- Skala tubuh sama (height_scale 1) agar hitbox & armor vanilla tidak aneh.
- Setiap hero punya satu warna aksen yang juga dipakai di item armor di game (lihat palet).
- Simpan varian tekstur di `textures/` dan daftarkan di `ysm.json` -> `files.player.texture`.
- Regenerasi starter: `python -I sevnworld-ysm-heroes/tools/gen_ysm_starters.py` (model yang sudah ada
  tidak ditimpa kecuali pakai `--force`).
