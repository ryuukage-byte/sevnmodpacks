package dev.sevnworld.heroes.registry;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.hero.HeroCatalog;
import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.DiggerItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.component.DyedItemColor;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Registers the 35 Legendary Equipment items (7 heroes x 4 armor + 1 signature weapon) from
 * {@link HeroCatalog}. No recipes exist for them: they only enter the world through rewards
 * (phase 5) or the creative tab.
 *
 * <p>Placeholder visuals until real textures exist: armor reuses the leather layers dyed in the
 * hero colour (works for both the worn model and the icon), weapons reuse vanilla models.
 */
public final class LegendaryItemRegistry {
    public static final DeferredRegister<ArmorMaterial> ARMOR_MATERIALS =
            DeferredRegister.create(Registries.ARMOR_MATERIAL, SevnHeroes.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(SevnHeroes.MODID);

    /** heroId -> [helmet, chestplate, leggings, boots, weapon] in that order. */
    private static final Map<String, List<DeferredItem<? extends Item>>> BY_HERO = new LinkedHashMap<>();
    private static final List<DeferredItem<ArmorItem>> ARMOR = new ArrayList<>();
    private static final List<DeferredItem<? extends Item>> ALL = new ArrayList<>();

    private static final ArmorItem.Type[] TYPES = {
            ArmorItem.Type.HELMET, ArmorItem.Type.CHESTPLATE, ArmorItem.Type.LEGGINGS, ArmorItem.Type.BOOTS};

    static {
        for (HeroCatalog.Entry hero : HeroCatalog.HEROES) {
            Holder<ArmorMaterial> material = registerMaterial(hero.id());
            List<DeferredItem<? extends Item>> set = new ArrayList<>();
            for (int i = 0; i < TYPES.length; i++) {
                String piece = HeroCatalog.ARMOR_PIECES.get(i);
                ArmorItem.Type type = TYPES[i];
                DeferredItem<ArmorItem> item = ITEMS.register(hero.id() + "_" + piece, () -> new ArmorItem(material, type,
                        legendary(hero, piece)
                                .durability(type.getDurability(37))
                                .component(DataComponents.DYED_COLOR, new DyedItemColor(hero.color(), false))));
                set.add(item);
                ARMOR.add(item);
            }
            set.add(registerWeapon(hero));
            BY_HERO.put(hero.id(), Collections.unmodifiableList(set));
            ALL.addAll(set);
        }
    }

    private static Holder<ArmorMaterial> registerMaterial(String heroId) {
        // Netherite-level protection; hero identity comes from set bonuses, not raw stats.
        DeferredHolder<ArmorMaterial, ArmorMaterial> holder = ARMOR_MATERIALS.register(heroId, () -> {
            EnumMap<ArmorItem.Type, Integer> defense = new EnumMap<>(ArmorItem.Type.class);
            defense.put(ArmorItem.Type.HELMET, 3);
            defense.put(ArmorItem.Type.CHESTPLATE, 8);
            defense.put(ArmorItem.Type.LEGGINGS, 6);
            defense.put(ArmorItem.Type.BOOTS, 3);
            defense.put(ArmorItem.Type.BODY, 11);
            ResourceLocation leather = ResourceLocation.withDefaultNamespace("leather");
            return new ArmorMaterial(defense, 15, SoundEvents.ARMOR_EQUIP_NETHERITE,
                    () -> Ingredient.of(Items.NETHERITE_INGOT),
                    List.of(new ArmorMaterial.Layer(leather, "", true),
                            new ArmorMaterial.Layer(leather, "_overlay", false)),
                    3.0f, 0.1f);
        });
        return holder;
    }

    private static DeferredItem<? extends Item> registerWeapon(HeroCatalog.Entry hero) {
        String name = hero.id() + "_" + hero.weaponName();
        Tier tier = Tiers.NETHERITE;
        return switch (hero.weapon()) {
            case SWORD -> ITEMS.register(name, () -> new SwordItem(tier,
                    legendary(hero, "weapon").attributes(SwordItem.createAttributes(tier, 3, -2.4f))));
            case DAGGER -> ITEMS.register(name, () -> new SwordItem(tier,
                    legendary(hero, "weapon").attributes(SwordItem.createAttributes(tier, 0, -1.6f))));
            case HAMMER -> ITEMS.register(name, () -> new SwordItem(tier,
                    legendary(hero, "weapon").attributes(SwordItem.createAttributes(tier, 5, -3.2f))));
            case STAFF -> ITEMS.register(name, () -> new SwordItem(tier,
                    legendary(hero, "weapon").attributes(SwordItem.createAttributes(tier, 1, -2.2f))));
            case AXE -> ITEMS.register(name, () -> new AxeItem(tier,
                    legendary(hero, "weapon").attributes(DiggerItem.createAttributes(tier, 5.0f, -3.0f))));
            case BOW -> ITEMS.register(name, () -> new BowItem(legendary(hero, "weapon").durability(1561)));
        };
    }

    private static Item.Properties legendary(HeroCatalog.Entry hero, String piece) {
        return new Item.Properties()
                .rarity(Rarity.EPIC)
                .fireResistant()
                .component(ModComponents.LEGENDARY.get(),
                        new ModComponents.LegendaryInfo(SevnHeroes.id(hero.id()), piece, 0));
    }

    public static List<DeferredItem<? extends Item>> all() {
        return ALL;
    }

    public static List<DeferredItem<ArmorItem>> armor() {
        return ARMOR;
    }

    public static Map<String, List<DeferredItem<? extends Item>>> byHero() {
        return BY_HERO;
    }

    private LegendaryItemRegistry() {}
}
