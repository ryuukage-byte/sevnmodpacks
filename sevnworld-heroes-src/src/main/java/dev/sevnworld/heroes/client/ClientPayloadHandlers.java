package dev.sevnworld.heroes.client;

import dev.sevnworld.heroes.network.HeroPayloads;
import net.minecraft.client.Minecraft;

/** Only referenced from inside lambdas in HeroNetworkHandler, so it loads on the client only. */
public final class ClientPayloadHandlers {

    public static void syncHeroes(HeroPayloads.SyncHeroes payload) {
        ClientHeroState.heroes = payload.heroes();
    }

    public static void playerHero(HeroPayloads.PlayerHero payload) {
        ClientHeroState.current = payload.hero();
        if (Minecraft.getInstance().screen instanceof HeroSelectionScreen screen && payload.hero().isPresent()) {
            screen.onClose();
        }
    }

    public static void openSelection() {
        Minecraft mc = Minecraft.getInstance();
        if (ClientHeroState.current.isEmpty()) mc.setScreen(new HeroSelectionScreen());
    }

    public static void abilityCooldown(HeroPayloads.AbilityCooldown payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        ClientHeroState.cooldownEnd.put(payload.hero(), mc.level.getGameTime() + payload.ticks());
    }

    public static void codexSync(HeroPayloads.CodexSync payload) {
        ClientHeroState.discovered = java.util.Set.copyOf(payload.discovered());
        ClientHeroState.claimed = java.util.Set.copyOf(payload.claimed());
        ClientHeroState.rewards = payload.rewards();
    }

    public static void openCodex() {
        Minecraft.getInstance().setScreen(new CodexScreen());
    }

    public static void playAnimation(HeroPayloads.PlayAnimation payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        if (mc.level.getEntity(payload.entityId()) instanceof net.minecraft.client.player.AbstractClientPlayer player) {
            dev.sevnworld.heroes.client.anim.HeroAnimationBridge.playAbility(player, payload.animation(), payload.speed());
        }
    }

    private ClientPayloadHandlers() {}
}
