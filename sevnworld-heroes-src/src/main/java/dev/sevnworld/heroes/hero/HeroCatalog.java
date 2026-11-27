package dev.sevnworld.heroes.hero;

import java.util.List;

/**
 * The fixed list of heroes whose equipment must exist as registered items.
 *
 * <p>Items have to be registered at startup, before datapacks load, so the set of hero IDs and
 * their weapon shape live here. Everything that is balance or presentation (passives, lore,
 * colours shown in the selection screen) is data in
 * {@code data/<ns>/sevnworld_heroes/hero/<id>.json} and handled by {@link HeroRegistry}.
 * Adding a hero = one line here + one JSON file + lang entries.
 */
public final class HeroCatalog {

    /** Weapon shape decides the item class and base stats of the signature weapon. */
    public enum WeaponKind { SWORD, STAFF, DAGGER, BOW, HAMMER, AXE }

    public record Entry(String id, String weaponName, WeaponKind weapon, int color) {}

    public static final List<Entry> HEROES = List.of(
            new Entry("knight",    "sword",  WeaponKind.SWORD,  0xB8C4D6),
            new Entry("mage",      "staff",  WeaponKind.STAFF,  0x6A4FC9),
            new Entry("rogue",     "dagger", WeaponKind.DAGGER, 0x3A3F4A),
            new Entry("ranger",    "bow",    WeaponKind.BOW,    0x4F7A3A),
            new Entry("paladin",   "hammer", WeaponKind.HAMMER, 0xE8C25A),
            new Entry("berserker", "axe",    WeaponKind.AXE,    0xA8322D),
            new Entry("druid",     "staff",  WeaponKind.STAFF,  0x7FB069)
    );

    public static final List<String> ARMOR_PIECES = List.of("helmet", "chestplate", "leggings", "boots");

    private HeroCatalog() {}
}
