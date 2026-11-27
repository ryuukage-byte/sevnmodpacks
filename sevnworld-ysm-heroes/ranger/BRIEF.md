# Ranger - Pembaca Angin

YSM model id: `sevn_ranger`  (folder `config/yes_steve_model/custom/sevn_ranger/`)
Hero id di mod: `sevnworld_heroes:ranger`

## Konsep
Pemburu hutan pulau. Jubah hijau berkerudung, kulit coklat, bulu burung laut putih.

**Siluet:** Kerudung + jubah bahu, quiver di punggung (bone terpisah di BackpackLocator), sarung tangan panahan.

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
| Primary | `#4F7A3A` |
| Dark | `#6E4B2A` |
| Trim/Metal | `#A3B86C` |
| Accent | `#EDE6D6` |

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:ranger_helmet` | Kerudung hijau dengan bulu putih |
| Chestplate | `sevnworld_heroes:ranger_chestplate` | Tunik kulit + jubah bahu, tali quiver |
| Leggings | `sevnworld_heroes:ranger_leggings` | Celana kain + pelindung lutut kulit |
| Boots | `sevnworld_heroes:ranger_boots` | Sepatu bot kulit tinggi dengan tali |
| Senjata | `sevnworld_heroes:ranger_bow` | **Windstring**: Busur panjang kayu terang, ujung dihiasi bulu, tali hijau pucat |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
Idle santai dengan busur di tangan kiri; extra: memeriksa anak panah, memandang jauh dengan tangan di dahi.

## Varian tekstur (opsional, seperti dark_knight)
- Greenwood (default)
- Autumn (oranye + coklat)
- Snowfield (putih + abu)

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
