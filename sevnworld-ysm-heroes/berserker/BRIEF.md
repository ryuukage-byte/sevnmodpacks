# Berserker - Amarah Utara

YSM model id: `sevn_berserker`  (folder `config/yes_steve_model/custom/sevn_berserker/`)
Hero id di mod: `sevnworld_heroes:berserker`

## Konsep
Pejuang buas dari pulau utara. Bulu tebal, besi kasar, cat perang merah, tulang sebagai hiasan.

**Siluet:** Bahu berbulu besar, helm bertanduk, lengan terbuka berbalut perban, kapak ganda besar.

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
| Primary | `#A8322D` |
| Dark | `#5A3B26` |
| Trim/Metal | `#6F7378` |
| Accent | `#E3D9C3` |

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:berserker_helmet` | Helm besi bertanduk, setengah wajah terbuka |
| Chestplate | `sevnworld_heroes:berserker_chestplate` | Mantel bulu bahu + pelat besi kasar, lengan terbuka |
| Leggings | `sevnworld_heroes:berserker_leggings` | Celana kulit + rok bulu |
| Boots | `sevnworld_heroes:berserker_boots` | Sepatu berbalut bulu dan tali |
| Senjata | `sevnworld_heroes:berserker_axe` | **Bloodreaver**: Kapak bermata ganda besar, besi gelap dengan noda merah, gagang dibalut kulit |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
Idle napas berat (dada naik-turun), bahu membungkuk; extra: memukul dada, mengaum.

## Varian tekstur (opsional, seperti dark_knight)
- Bloodreaver (default)
- Frostborn (biru es + putih)
- Ashen (abu + oranye bara)

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
