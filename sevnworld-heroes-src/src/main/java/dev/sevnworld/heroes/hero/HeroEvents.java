package dev.sevnworld.heroes.hero;

import dev.sevnworld.heroes.network.HeroNetworkHandler;
import dev.sevnworld.heroes.reward.RewardManager;
import dev.sevnworld.heroes.reward.RewardRegistry;
import net.minecraft.ChatFormatting;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.AddReloadListenerEvent;
import net.neoforged.neoforge.event.OnDatapackSyncEvent;
import net.neoforged.neoforge.event.entity.player.AdvancementEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/** Game-bus events: reload listener, sync, passive refresh and the "choose your hero" prompt. */
public final class HeroEvents {

    /** Granted by the SevnWorld Onboarding datapack once MCA Destiny has placed the player. */
    public static final ResourceLocation ARRIVED = ResourceLocation.fromNamespaceAndPath("sevnworld", "onboarding/arrived");

    @SubscribeEvent
    public static void onAddReloadListeners(AddReloadListenerEvent event) {
        event.addListener(new HeroRegistry());
        event.addListener(new RewardRegistry());
        event.addListener(new dev.sevnworld.heroes.forge.ForgeTierRegistry());
    }

    /** Fires for a joining player and for everyone after /reload. */
    @SubscribeEvent
    public static void onDatapackSync(OnDatapackSyncEvent event) {
        event.getRelevantPlayers().forEach(player -> {
            HeroNetworkHandler.sendHeroes(player);
            HeroPassiveHandler.refresh(player);
            SetBonusHandler.refresh(player, true);
            RewardManager.checkAll(player);
            dev.sevnworld.heroes.codex.CodexManager.sync(player);
        });
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        HeroPassiveHandler.refresh(player);
        HeroNetworkHandler.sendPlayerHero(player);
        HeroNetworkHandler.sendAllCooldowns(player);
        QuestHooks.backfill(player);
        if (HeroSelectionManager.heroOf(player).isEmpty() && onboardingDone(player)) prompt(player);
    }

    @SubscribeEvent
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            HeroPassiveHandler.refresh(player);
            SetBonusHandler.refresh(player, true);
        }
    }

    @SubscribeEvent
    public static void onChangeDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) HeroPassiveHandler.refresh(player);
    }

    /**
     * Right after the player lands at their MCA Destiny location.
     *
     * <p>Uses the progress event, not AdvancementEarnEvent: NeoForge 1.21.1 only fires the earn
     * event for advancements with a display, and {@code arrived} is deliberately hidden.
     */
    @SubscribeEvent
    public static void onAdvancement(AdvancementEvent.AdvancementProgressEvent event) {
        if (event.getProgressType() != AdvancementEvent.AdvancementProgressEvent.ProgressType.GRANT) return;
        if (!event.getAdvancementProgress().isDone() || !(event.getEntity() instanceof ServerPlayer player)) return;
        if (event.getAdvancement().id().equals(ARRIVED) && HeroSelectionManager.heroOf(player).isEmpty()) {
            prompt(player);
        }
        RewardManager.checkAll(player); // advancement-triggered rewards
    }

    /**
     * True once the onboarding has finished. If the onboarding datapack is not installed (for
     * example a server without it), the player is prompted straight away.
     */
    private static boolean onboardingDone(ServerPlayer player) {
        AdvancementHolder holder = player.server.getAdvancements().get(ARRIVED);
        return holder == null || player.getAdvancements().getOrStartProgress(holder).isDone();
    }

    public static void prompt(ServerPlayer player) {
        HeroNetworkHandler.openSelection(player);
        player.sendSystemMessage(Component.translatable("message.sevnworld_heroes.choose_hint")
                .withStyle(Style.EMPTY.withColor(ChatFormatting.YELLOW)
                        .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, "/hero"))));
    }

    private HeroEvents() {}
}
