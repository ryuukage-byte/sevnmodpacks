package dev.sevnworld.heroes.hero;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.registry.ModAttributes;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.player.Player;

/** Shared helpers for the transient attribute modifiers this mod puts on players. */
final class Modifiers {

    static void add(Player player, ResourceLocation id, HeroDefinition.Passive mod) {
        AttributeInstance inst = player.getAttribute(mod.attribute());
        if (inst == null) {
            SevnHeroes.LOG.warn("Player has no attribute {}", mod.attribute().getRegisteredName());
            return;
        }
        inst.removeModifier(id);
        inst.addTransientModifier(new AttributeModifier(id, mod.amount(), mod.operation()));
    }

    /** Removes every modifier of ours whose id path starts with {@code prefix}. */
    static void removePrefixed(Player player, String prefix) {
        for (Holder<Attribute> attr : referencedAttributes()) {
            AttributeInstance inst = player.getAttribute(attr);
            if (inst == null) continue;
            inst.getModifiers().stream()
                    .map(AttributeModifier::id)
                    .filter(id -> id.getNamespace().equals(SevnHeroes.MODID) && id.getPath().startsWith(prefix))
                    .toList()
                    .forEach(inst::removeModifier);
        }
    }

    /** Our own bonus attributes plus every attribute any hero JSON mentions. */
    private static Set<Holder<Attribute>> referencedAttributes() {
        Set<Holder<Attribute>> out = new LinkedHashSet<>(List.of(ModAttributes.RANGED_DAMAGE, ModAttributes.MAGIC_DAMAGE,
                ModAttributes.HEALING, ModAttributes.REGENERATION));
        for (HeroDefinition def : HeroRegistry.all().values()) {
            def.passives().forEach(p -> out.add(p.attribute()));
            def.setBonuses().values().forEach(list -> list.forEach(p -> out.add(p.attribute())));
            def.resonance().ifPresent(r -> r.modifiers().forEach(p -> out.add(p.attribute())));
        }
        return out;
    }

    private Modifiers() {}
}
