# Rogue - Bayangan Dermaga

YSM model id: `sevn_rogue`  (folder `config/yes_steve_model/custom/sevn_rogue/`)
Hero id di mod: `sevnworld_heroes:rogue`

## Konsep
Pencuri dermaga yang bergerak di malam hari. Kulit gelap berlapis, syal penutup wajah, aksen teal.

**Siluet:** Tudung + masker setengah wajah, banyak sabuk dan kantong, syal panjang yang berkibar.

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
| Primary | `#3A3F4A` |
| Dark | `#16181D` |
| Trim/Metal | `#6B4A33` |
| Accent | `#2FA39A` |

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:rogue_helmet` | Tudung + masker kain, mata terlihat |
| Chestplate | `sevnworld_heroes:rogue_chestplate` | Rompi kulit berlapis, tali silang, pisau lempar di dada |
| Leggings | `sevnworld_heroes:rogue_leggings` | Celana ketat + pelindung paha kulit |
| Boots | `sevnworld_heroes:rogue_boots` | Sepatu lembut tanpa suara, tali sampai betis |
| Senjata | `sevnworld_heroes:rogue_dagger` | **Shadowfang**: Belati melengkung pendek, bilah gelap dengan garis teal |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
Idle membungkuk siaga, berat badan ke depan; lari lebih rendah; extra: memutar belati di jari.

## Varian tekstur (opsional, seperti dark_knight)
- Night Dock (default)
- Sand Viper (krem + coklat)
- Blood Moon (hitam + merah)

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
