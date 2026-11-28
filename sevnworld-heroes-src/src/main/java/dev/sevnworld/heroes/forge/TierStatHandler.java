package dev.sevnworld.heroes.forge;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.hero.HeroCatalog;
import dev.sevnworld.heroes.registry.ModAttributes;
import dev.sevnworld.heroes.registry.ModComponents;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;

/**
 * Stats gained per upgrade tier, added on top of the item's own attributes.
 *
 * <p>Computed from the item's tier component alone, so client tooltips and server combat always
 * agree without any syncing. Each tier adds (cumulative):
 * <ul>
 *   <li>armor piece: +1 armor, +0.5 toughness</li>
 *   <li>melee weapon: +1.5 attack damage</li>
 *   <li>staff: +0.5 attack damage, +5% magic damage</li>
 *   <li>bow: +5% ranged damage</li>
 * </ul>
 * Abilities also get 15% stronger per tier (see AbilityManager).
 */
public final class TierStatHandler {

    @SubscribeEvent
    public static void onItemAttributes(ItemAttributeModifierEvent event) {
        ItemStack stack = event.getItemStack();
        ModComponents.LegendaryInfo info = stack.get(ModComponents.LEGENDARY.get());
        if (info == null || info.tier() <= 0) return;
        int t = info.tier();

        if (stack.getItem() instanceof ArmorItem armor) {
            EquipmentSlotGroup group = EquipmentSlotGroup.bySlot(armor.getEquipmentSlot());
            add(event, Attributes.ARMOR, "tier/" + info.piece() + "/armor", 1.0 * t, group);
            add(event, Attributes.ARMOR_TOUGHNESS, "tier/" + info.piece() + "/toughness", 0.5 * t, group);
            return;
        }
        HeroCatalog.WeaponKind kind = HeroCatalog.HEROES.stream().filter(e -> e.id().equals(info.hero().getPath()))
                .map(HeroCatalog.Entry::weapon).findFirst().orElse(HeroCatalog.WeaponKind.SWORD);
        switch (kind) {
            case BOW -> add(event, ModAttributes.RANGED_DAMAGE, "tier/weapon/ranged", 0.05 * t, EquipmentSlotGroup.MAINHAND);
            case STAFF -> {
                add(event, Attributes.ATTACK_DAMAGE, "tier/weapon/damage", 0.5 * t, EquipmentSlotGroup.MAINHAND);
                add(event, ModAttributes.MAGIC_DAMAGE, "tier/weapon/magic", 0.05 * t, EquipmentSlotGroup.MAINHAND);
            }
            default -> add(event, Attributes.ATTACK_DAMAGE, "tier/weapon/damage", 1.5 * t, EquipmentSlotGroup.MAINHAND);
        }
    }

    private static void add(ItemAttributeModifierEvent event, Holder<Attribute> attr, String path, double amount, EquipmentSlotGroup group) {
        ResourceLocation id = SevnHeroes.id(path);
        event.addModifier(attr, new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_VALUE), group);
    }

    private TierStatHandler() {}
}
