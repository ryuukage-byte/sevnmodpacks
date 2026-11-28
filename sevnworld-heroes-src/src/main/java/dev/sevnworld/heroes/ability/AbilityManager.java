package dev.sevnworld.heroes.ability;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.hero.HeroDefinition;
import dev.sevnworld.heroes.hero.HeroRegistry;
import dev.sevnworld.heroes.hero.SetBonusHandler;
import dev.sevnworld.heroes.network.HeroNetworkHandler;
import dev.sevnworld.heroes.registry.ModAttachments;
import dev.sevnworld.heroes.registry.ModComponents;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

/**
 * Handles the "use ability" request. The client only says "I pressed the key"; which ability,
 * whether it is off cooldown and how strong it is are all decided here.
 */
public final class AbilityManager {

    /** Each upgrade tier (phase 6) makes the ability 15% stronger. */
    private static final double POWER_PER_TIER = 0.15;

    public static void tryUse(ServerPlayer player) {
        if (player.isSpectator() || !player.isAlive()) return;
        ItemStack stack = player.getMainHandItem();
        ModComponents.LegendaryInfo info = stack.get(ModComponents.LEGENDARY.get());
        if (info == null || !info.isWeapon()) {
            player.displayClientMessage(Component.translatable("message.sevnworld_heroes.ability.no_weapon")
                    .withStyle(ChatFormatting.GRAY), true);
            return;
        }
        ResourceLocation hero = info.hero();
        Optional<HeroDefinition.Ability> spec = HeroRegistry.get(hero).flatMap(HeroDefinition::ability);
        if (spec.isEmpty()) return;
        HeroAbilities.HeroAbility ability = HeroAbilities.get(spec.get().type());
        if (ability == null) {
            SevnHeroes.LOG.warn("Hero {} uses unknown ability type {}", hero, spec.get().type());
            return;
        }

        long now = player.serverLevel().getGameTime();
        Map<ResourceLocation, Long> cooldowns = player.getData(ModAttachments.COOLDOWNS);
        long readyAt = cooldowns.getOrDefault(hero, 0L);
        if (now < readyAt) {
            long left = readyAt - now;
            player.displayClientMessage(Component.translatable("message.sevnworld_heroes.ability.cooldown",
                    abilityName(spec.get().type()), String.format("%.1f", left / 20.0)).withStyle(ChatFormatting.GRAY), true);
            HeroNetworkHandler.sendCooldown(player, hero, (int) left); // re-sync a client that lost track
            return;
        }

        double power = spec.get().power() * (1.0 + POWER_PER_TIER * info.tier());
        if (!ability.use(player, stack, power)) return;
        dev.sevnworld.heroes.hero.QuestHooks.complete(player, dev.sevnworld.heroes.hero.QuestHooks.FIRST_ABILITY);
        HeroNetworkHandler.broadcastAnimation(player, SevnHeroes.id("ability_" + spec.get().type().getPath()), 1.0f);

        int cooldown = spec.get().cooldown();
        if (SetBonusHandler.hasResonance(player, hero)) {
            double mult = HeroRegistry.get(hero).flatMap(HeroDefinition::resonance)
                    .map(HeroDefinition.Resonance::cooldownMultiplier).orElse(1.0);
            cooldown = (int) Math.round(cooldown * mult);
        }
        Map<ResourceLocation, Long> next = new HashMap<>(cooldowns);
        next.put(hero, now + cooldown);
        player.setData(ModAttachments.COOLDOWNS, Map.copyOf(next));
        HeroNetworkHandler.sendCooldown(player, hero, cooldown);
        player.displayClientMessage(abilityName(spec.get().type()).withStyle(ChatFormatting.GOLD), true);
    }

    public static net.minecraft.network.chat.MutableComponent abilityName(ResourceLocation type) {
        return Component.translatable("ability." + type.getNamespace() + "." + type.getPath());
    }

    private AbilityManager() {}
}
