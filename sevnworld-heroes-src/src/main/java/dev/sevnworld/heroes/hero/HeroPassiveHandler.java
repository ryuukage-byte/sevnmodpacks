package dev.sevnworld.heroes.hero;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.registry.ModAttachments;
import dev.sevnworld.heroes.registry.ModAttributes;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * Applies the selected hero's passives as transient attribute modifiers and turns the custom
 * bonus attributes into real effects.
 *
 * <p>Modifiers are transient (not saved), so they are rebuilt from the attachment on login,
 * respawn, dimension change and datapack reload; a balance change in JSON therefore takes
 * effect without touching saved player files.
 */
public final class HeroPassiveHandler {
    private static final String PREFIX = "hero_passive_";

    /** Removes old hero modifiers and applies the current hero's ones. Server side only. */
    public static void refresh(Player player) {
        clear(player);
        var data = player.getData(ModAttachments.HERO_DATA);
        data.hero().flatMap(HeroRegistry::get).ifPresent(def -> {
            List<HeroDefinition.Passive> passives = def.passives();
            for (int i = 0; i < passives.size(); i++) {
                HeroDefinition.Passive p = passives.get(i);
                AttributeInstance inst = player.getAttribute(p.attribute());
                if (inst == null) {
                    SevnHeroes.LOG.warn("Player has no attribute {}", p.attribute().getRegisteredName());
                    continue;
                }
                ResourceLocation id = SevnHeroes.id(PREFIX + i);
                inst.removeModifier(id);
                inst.addTransientModifier(new AttributeModifier(id, p.amount(), p.operation()));
            }
        });
    }

    /** Clears every hero passive modifier this mod may have added. */
    public static void clear(Player player) {
        for (var attr : List.of(ModAttributes.RANGED_DAMAGE, ModAttributes.MAGIC_DAMAGE,
                ModAttributes.HEALING, ModAttributes.REGENERATION)) {
            AttributeInstance inst = player.getAttribute(attr);
            if (inst != null) removeOurs(inst);
        }
        HeroRegistry.all().values().forEach(def -> def.passives().forEach(p -> {
            AttributeInstance inst = player.getAttribute(p.attribute());
            if (inst != null) removeOurs(inst);
        }));
    }

    private static void removeOurs(AttributeInstance inst) {
        inst.getModifiers().stream()
                .map(AttributeModifier::id)
                .filter(id -> id.getNamespace().equals(SevnHeroes.MODID) && id.getPath().startsWith(PREFIX))
                .toList()
                .forEach(inst::removeModifier);
    }

    private static double value(Player player, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attr) {
        AttributeInstance inst = player.getAttribute(attr);
        return inst == null ? 0.0 : inst.getValue();
    }

    /** Ranger (projectiles) and Mage (#c:is_magic damage) bonuses, applied before armor. */
    @SubscribeEvent
    public static void onIncomingDamage(LivingIncomingDamageEvent event) {
        DamageSource source = event.getSource();
        if (!(source.getEntity() instanceof Player attacker)) return;
        double bonus = 0.0;
        if (source.is(DamageTypeTags.IS_PROJECTILE)) bonus += value(attacker, ModAttributes.RANGED_DAMAGE);
        if (source.is(Tags.DamageTypes.IS_MAGIC)) bonus += value(attacker, ModAttributes.MAGIC_DAMAGE);
        if (bonus > 0) event.setAmount((float) (event.getAmount() * (1.0 + bonus)));
    }

    /**
     * Paladin boosts every heal; Druid boosts heals received while Regeneration is active.
     * LivingHealEvent does not say where a heal came from, so the Regeneration effect is the
     * reliable signal for "regeneration effectiveness".
     */
    @SubscribeEvent
    public static void onHeal(LivingHealEvent event) {
        LivingEntity entity = event.getEntity();
        if (!(entity instanceof Player player)) return;
        double bonus = value(player, ModAttributes.HEALING);
        if (player.hasEffect(MobEffects.REGENERATION)) bonus += value(player, ModAttributes.REGENERATION);
        if (bonus > 0) event.setAmount((float) (event.getAmount() * (1.0 + bonus)));
    }

    private HeroPassiveHandler() {}
}
