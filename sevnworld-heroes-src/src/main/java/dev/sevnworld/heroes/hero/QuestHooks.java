package dev.sevnworld.heroes.hero;

import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.advancements.AdvancementProgress;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;

/**
 * Completes SevnWorld quests (advancements in the onboarding datapack) that vanilla triggers
 * cannot see: choosing a hero, using an ability, Resonance, forge upgrades.
 *
 * <p>Those quests use the {@code minecraft:impossible} trigger and are completed from here. If
 * the onboarding datapack is not installed the advancement does not exist and this does
 * nothing, so the hero mod still works on its own.
 */
public final class QuestHooks {
    public static final ResourceLocation HERO_CHOSEN = quest("m_hero");
    public static final ResourceLocation FIRST_ABILITY = quest("s_ability");
    public static final ResourceLocation RESONANCE = quest("s_resonance");
    public static final ResourceLocation AWAKENED = quest("s_awakened");
    public static final ResourceLocation TRANSCENDENT = quest("m_transcendent");

    private static ResourceLocation quest(String path) {
        return ResourceLocation.fromNamespaceAndPath("sevnworld", "quest/" + path);
    }

    public static void complete(ServerPlayer player, ResourceLocation id) {
        AdvancementHolder holder = player.server.getAdvancements().get(id);
        if (holder == null) return;
        AdvancementProgress progress = player.getAdvancements().getOrStartProgress(holder);
        if (progress.isDone()) return;
        for (String criterion : progress.getRemainingCriteria()) {
            player.getAdvancements().award(holder, criterion);
        }
    }

    /** On login: catch up quests whose state already exists (hero chosen before this update). */
    public static void backfill(ServerPlayer player) {
        if (HeroSelectionManager.heroOf(player).isPresent()) complete(player, HERO_CHOSEN);
    }

    private QuestHooks() {}
}
