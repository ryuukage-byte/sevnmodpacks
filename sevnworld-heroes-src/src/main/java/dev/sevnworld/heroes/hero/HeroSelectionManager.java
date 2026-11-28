package dev.sevnworld.heroes.hero;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.data.HeroPlayerData;
import dev.sevnworld.heroes.network.HeroNetworkHandler;
import dev.sevnworld.heroes.network.HeroPayloads;
import dev.sevnworld.heroes.registry.ModAttachments;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;

/**
 * The only place that changes a player's hero. Every path (selection screen packet, command,
 * admin reset) goes through here, so the "choose once" rule is enforced in one spot.
 */
public final class HeroSelectionManager {

    public enum Result { OK, ALREADY_CHOSEN, UNKNOWN_HERO }

    public static Optional<ResourceLocation> heroOf(ServerPlayer player) {
        return player.getData(ModAttachments.HERO_DATA).hero();
    }

    /**
     * @param force true for admin commands: allows replacing an existing choice.
     */
    public static Result select(ServerPlayer player, ResourceLocation heroId, boolean force) {
        if (HeroRegistry.get(heroId).isEmpty()) return Result.UNKNOWN_HERO;
        HeroPlayerData data = player.getData(ModAttachments.HERO_DATA);
        if (data.hero().isPresent() && !force) return Result.ALREADY_CHOSEN;

        player.setData(ModAttachments.HERO_DATA, data.withHero(Optional.of(heroId)));
        HeroPassiveHandler.refresh(player);
        SetBonusHandler.refresh(player, true);
        HeroNetworkHandler.sendPlayerHero(player);

        player.sendSystemMessage(Component.translatable("message.sevnworld_heroes.selected",
                heroName(heroId).withStyle(ChatFormatting.GOLD)));
        player.level().playSound(null, player.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE,
                SoundSource.PLAYERS, 0.7f, 1.0f);
        SevnHeroes.LOG.info("{} chose hero {}", player.getGameProfile().getName(), heroId);
        // Rewards earned before choosing were waiting for a hero; pay them out now.
        dev.sevnworld.heroes.reward.RewardManager.checkAll(player);
        QuestHooks.complete(player, QuestHooks.HERO_CHOSEN);
        return Result.OK;
    }

    public static void reset(ServerPlayer player) {
        HeroPlayerData data = player.getData(ModAttachments.HERO_DATA);
        player.setData(ModAttachments.HERO_DATA, data.withHero(Optional.empty()));
        HeroPassiveHandler.clear(player);
        SetBonusHandler.refresh(player, true);
        HeroNetworkHandler.sendPlayerHero(player);
    }

    public static net.minecraft.network.chat.MutableComponent heroName(ResourceLocation heroId) {
        return Component.translatable("hero." + heroId.getNamespace() + "." + heroId.getPath());
    }

    /** What the selection screen shows: built on the server from the JSON definitions. */
    public static List<HeroPayloads.HeroSummary> summaries() {
        List<HeroPayloads.HeroSummary> out = new ArrayList<>();
        HeroRegistry.all().forEach((id, def) -> {
            List<Component> lines = new ArrayList<>();
            for (HeroDefinition.Passive p : def.passives()) lines.add(describe(p));
            List<HeroPayloads.SetTier> sets = new ArrayList<>();
            def.setBonuses().forEach((pieces, mods) -> sets.add(new HeroPayloads.SetTier(pieces,
                    mods.stream().map(HeroSelectionManager::describe).toList())));
            def.resonance().ifPresent(r -> {
                List<Component> res = new ArrayList<>(r.modifiers().stream().map(HeroSelectionManager::describe).toList());
                if (r.cooldownMultiplier() < 1.0) {
                    res.add(Component.translatable("tooltip.sevnworld_heroes.cooldown_reduction",
                            Math.round((1.0 - r.cooldownMultiplier()) * 100)).withStyle(ChatFormatting.BLUE));
                }
                sets.add(new HeroPayloads.SetTier(HeroPayloads.SetTier.RESONANCE, res));
            });
            out.add(new HeroPayloads.HeroSummary(id, def.color(), lines, sets,
                    def.ability().map(HeroDefinition.Ability::type), def.ability().map(HeroDefinition.Ability::cooldown).orElse(0)));
        });
        return out;
    }

    /** "+8% Armor" style line, same wording vanilla uses for attribute tooltips. */
    static Component describe(HeroDefinition.Passive p) {
        double shown = p.operation() == AttributeModifier.Operation.ADD_VALUE && !isFraction(p)
                ? p.amount() : p.amount() * 100.0;
        String key = p.operation() == AttributeModifier.Operation.ADD_VALUE && !isFraction(p)
                ? "attribute.modifier.plus.0" : "attribute.modifier.plus.1";
        return Component.translatable(key,
                        net.minecraft.world.item.component.ItemAttributeModifiers.ATTRIBUTE_MODIFIER_FORMAT.format(shown),
                        Component.translatable(p.attribute().value().getDescriptionId()))
                .withStyle(ChatFormatting.BLUE);
    }

    /** Our bonus attributes store fractions even with add_value, so show them as percent. */
    private static boolean isFraction(HeroDefinition.Passive p) {
        return p.attribute().unwrapKey().map(k -> k.location().getNamespace().equals(SevnHeroes.MODID)).orElse(false);
    }

    private HeroSelectionManager() {}
}
