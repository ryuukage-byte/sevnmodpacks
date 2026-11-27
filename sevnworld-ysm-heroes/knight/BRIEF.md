# Knight - Penjaga Sumpah

YSM model id: `sevn_knight`  (folder `config/yes_steve_model/custom/sevn_knight/`)
Hero id di mod: `sevnworld_heroes:knight`

## Konsep
Ksatria pelabuhan yang bersumpah menjaga kepulauan. Pelat baja terang, tabard biru tua, aksen emas, jubah merah anggur. Postur tegak, bahu lebar.

**Siluet:** Pauldron bulat besar, helm dengan visor celah, jubah pendek sampai lutut, perisai bundar di punggung (opsional).

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
| Primary | `#B8C4D6` |
| Dark | `#2B3A55` |
| Trim/Metal | `#D4AF37` |
| Accent | `#7A1F2B` |

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:knight_helmet` | Helm visor bertepi emas, jambul merah kecil di puncak |
| Chestplate | `sevnworld_heroes:knight_chestplate` | Pelat dada + tabard biru dengan lambang jangkar emas |
| Leggings | `sevnworld_heroes:knight_leggings` | Cuisse baja, rok rantai pendek |
| Boots | `sevnworld_heroes:knight_boots` | Sabaton baja, ujung runcing |
| Senjata | `sevnworld_heroes:knight_sword` | **Oathblade**: Pedang panjang satu tangan, crossguard emas berbentuk jangkar, bilah lurus terang |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
Idle siaga dengan pedang diturunkan; jalan mantap; extra: hormat pedang ke dada, tancapkan pedang ke tanah.

## Varian tekstur (opsional, seperti dark_knight)
- Steel Oath (default)
- Black Tide (baja gelap + perak)
- Crimson Banner (merah + emas)

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
