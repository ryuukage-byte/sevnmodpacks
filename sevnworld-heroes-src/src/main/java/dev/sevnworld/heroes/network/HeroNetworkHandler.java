package dev.sevnworld.heroes.network;

import dev.sevnworld.heroes.ability.AbilityManager;
import dev.sevnworld.heroes.hero.HeroSelectionManager;
import dev.sevnworld.heroes.registry.ModAttachments;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

/**
 * Registers payloads. Client handlers are lambdas that call into
 * {@code dev.sevnworld.heroes.client.ClientPayloadHandlers}; a lambda body is only linked when it
 * runs, so the dedicated server never loads client classes.
 */
public final class HeroNetworkHandler {

    public static void register(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar reg = event.registrar("1");

        reg.playToClient(HeroPayloads.SyncHeroes.TYPE, HeroPayloads.SyncHeroes.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.ClientPayloadHandlers.syncHeroes(p));
        reg.playToClient(HeroPayloads.PlayerHero.TYPE, HeroPayloads.PlayerHero.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.ClientPayloadHandlers.playerHero(p));
        reg.playToClient(HeroPayloads.OpenSelection.TYPE, HeroPayloads.OpenSelection.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.ClientPayloadHandlers.openSelection());

        reg.playToClient(HeroPayloads.AbilityCooldown.TYPE, HeroPayloads.AbilityCooldown.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.ClientPayloadHandlers.abilityCooldown(p));

        reg.playToClient(HeroPayloads.ForgeInfo.TYPE, HeroPayloads.ForgeInfo.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.LegendaryForgeScreen.receive(p));

        reg.playToClient(HeroPayloads.CodexSync.TYPE, HeroPayloads.CodexSync.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.ClientPayloadHandlers.codexSync(p));
        reg.playToClient(HeroPayloads.OpenCodex.TYPE, HeroPayloads.OpenCodex.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.ClientPayloadHandlers.openCodex());
        reg.playToClient(HeroPayloads.PlayAnimation.TYPE, HeroPayloads.PlayAnimation.STREAM_CODEC,
                (p, ctx) -> dev.sevnworld.heroes.client.ClientPayloadHandlers.playAnimation(p));

        reg.playToServer(HeroPayloads.SelectHero.TYPE, HeroPayloads.SelectHero.STREAM_CODEC,
                HeroNetworkHandler::onSelectHero);
        reg.playToServer(HeroPayloads.UseAbility.TYPE, HeroPayloads.UseAbility.STREAM_CODEC,
                (p, ctx) -> {
                    if (ctx.player() instanceof ServerPlayer player) AbilityManager.tryUse(player);
                });
    }

    private static void onSelectHero(HeroPayloads.SelectHero payload, IPayloadContext ctx) {
        if (!(ctx.player() instanceof ServerPlayer player)) return;
        switch (HeroSelectionManager.select(player, payload.hero(), false)) {
            case OK -> {}
            case ALREADY_CHOSEN -> player.sendSystemMessage(
                    Component.translatable("message.sevnworld_heroes.already_chosen").withStyle(ChatFormatting.RED));
            case UNKNOWN_HERO -> player.sendSystemMessage(
                    Component.translatable("message.sevnworld_heroes.unknown").withStyle(ChatFormatting.RED));
        }
    }

    public static void sendHeroes(ServerPlayer player) {
        PacketDistributor.sendToPlayer(player, new HeroPayloads.SyncHeroes(HeroSelectionManager.summaries()));
    }

    public static void sendPlayerHero(ServerPlayer player) {
        PacketDistributor.sendToPlayer(player, new HeroPayloads.PlayerHero(HeroSelectionManager.heroOf(player)));
    }

    public static void openSelection(ServerPlayer player) {
        PacketDistributor.sendToPlayer(player, HeroPayloads.OpenSelection.INSTANCE);
    }

    public static void sendCooldown(ServerPlayer player, ResourceLocation hero, int ticks) {
        PacketDistributor.sendToPlayer(player, new HeroPayloads.AbilityCooldown(hero, ticks));
    }

    /** On login: cooldowns are saved server side, the client HUD starts empty. */
    public static void sendAllCooldowns(ServerPlayer player) {
        long now = player.serverLevel().getGameTime();
        player.getData(ModAttachments.COOLDOWNS).forEach((hero, readyAt) -> {
            if (readyAt > now) sendCooldown(player, hero, (int) (readyAt - now));
        });
    }

    /** Broadcasts a one-shot ability/action animation to the casting player and everyone tracking them. */
    public static void broadcastAnimation(ServerPlayer source, ResourceLocation animation, float speed) {
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(
                source, new HeroPayloads.PlayAnimation(source.getId(), animation, speed));
    }

    private HeroNetworkHandler() {}
}
