package dev.sevnworld.heroes.registry;

import dev.sevnworld.heroes.SevnHeroes;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.RangedAttribute;
import net.neoforged.neoforge.event.entity.EntityAttributeModificationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Bonus attributes that vanilla 1.21.1 does not have. Each one is a fraction added on top of
 * the normal value (0.08 = +8%), so hero passives, set bonuses and future upgrades can all
 * stack on the same attribute through ordinary attribute modifiers.
 */
public final class ModAttributes {
    public static final DeferredRegister<Attribute> REGISTER =
            DeferredRegister.create(Registries.ATTRIBUTE, SevnHeroes.MODID);

    public static final DeferredHolder<Attribute, Attribute> RANGED_DAMAGE = bonus("ranged_damage");
    public static final DeferredHolder<Attribute, Attribute> MAGIC_DAMAGE = bonus("magic_damage");
    public static final DeferredHolder<Attribute, Attribute> HEALING = bonus("healing_effectiveness");
    public static final DeferredHolder<Attribute, Attribute> REGENERATION = bonus("regeneration_effectiveness");

    private static DeferredHolder<Attribute, Attribute> bonus(String name) {
        return REGISTER.register(name, () -> new RangedAttribute(
                "attribute.name." + SevnHeroes.MODID + "." + name, 0.0, 0.0, 10.0).setSyncable(true));
    }

    public static void attachToPlayers(EntityAttributeModificationEvent event) {
        event.add(EntityType.PLAYER, RANGED_DAMAGE);
        event.add(EntityType.PLAYER, MAGIC_DAMAGE);
        event.add(EntityType.PLAYER, HEALING);
        event.add(EntityType.PLAYER, REGENERATION);
    }

    private ModAttributes() {}
}
