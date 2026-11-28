# SevnWorld: Kepulauan Legenda

Modpack petualangan bahari co-op untuk Minecraft **1.21.1 / NeoForge 21.1**. Isinya pelayaran antar pulau, 7 hero legenda, desa yang hidup, naga, dan dapur musiman.

- Tujuan, hidangan, dan aturan menambah mod ada di [MODPACK.md](MODPACK.md).
- Daftar mod per kategori ada di [MODS.md](MODS.md).

## Isi repo

| Folder | Isi |
|---|---|
| `sevnworld-heroes-src/` | Source mod **SevnWorld Legendary Heroes** (NeoForge, ModDevGradle) |
| `sevnworld-onboarding-src/` | Datapack/mod onboarding: kit awal, Jurnal Pelaut (Patchouli), integrasi MCA Destiny |
| `sevnworld-ysm-heroes/` | Starter model Yes Steve Model untuk 7 hero, brief desain, palet warna |
| `config/` | Konfigurasi mod (hanya file teks; cache dan data login tidak ikut) |
| `config/yes_steve_model/custom/sevn_*` | Model YSM placeholder 7 hero |
| `kubejs/`, `defaultconfigs/` | Script dan default config modpack |
| `mods/` | Hanya jar buatan sendiri; daftar mod pihak ketiga ada di [MODS.md](MODS.md) |

## Legendary Hero System

Ada 7 hero: Knight, Mage, Rogue, Ranger, Paladin, Berserker, dan Druid. Setiap hero punya bonus pasif, 4 bagian armor, dan 1 senjata khas.

Fitur yang sudah ada:
- **Pilih hero.** Sekali pilih, permanen.
- **Bonus set.** Ada bonus untuk 2, 3, dan 4 bagian, ditambah Resonance saat set lengkap, senjata khas, dan hero yang sama dipakai bersamaan.
- **Kemampuan senjata.** Ditekan dengan tombol `N`.
- **Hadiah terjamin.** Setiap milestone memberi satu item dan hanya bisa diklaim sekali. Daftarnya bisa dilihat dengan `/hero rewards`.
- **Upgrade tier di Legendary Forge.** Urutannya Legendary → Awakened → Ascended → Transcendent.

Semua balance ditulis sebagai data JSON. File-nya dibuat oleh `sevnworld-heroes-src/tools/gen_resources.py`.

### Build

```powershell
cd sevnworld-heroes-src
$env:JAVA_HOME = "<path ke JDK 21>"
./gradlew build
```

Hasil build ada di `build/libs/sevnworld_heroes-<versi>.jar`. Salin file itu ke folder `mods/`.
