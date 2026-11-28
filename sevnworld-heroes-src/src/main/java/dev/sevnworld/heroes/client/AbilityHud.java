package dev.sevnworld.heroes.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.sevnworld.heroes.network.HeroPayloads;
import dev.sevnworld.heroes.registry.ModComponents;
import net.minecraft.ChatFormatting;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/** Ability key (default N), Codex key (default O) and the small "ability ready / 12s" text next to the hotbar. */
public final class AbilityHud {

    public static final KeyMapping KEY = new KeyMapping("key.sevnworld_heroes.ability", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_N, "key.categories.sevnworld_heroes");

    public static final KeyMapping CODEX_KEY = new KeyMapping("key.sevnworld_heroes.codex", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_O, "key.categories.sevnworld_heroes");

    static void onClientTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        while (CODEX_KEY.consumeClick()) {
            if (mc.player != null && mc.screen == null) mc.setScreen(new CodexScreen());
        }
        while (KEY.consumeClick()) {
            if (mc.player != null && mc.screen == null) PacketDistributor.sendToServer(HeroPayloads.UseAbility.INSTANCE);
        }
    }

    static void render(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null || mc.options.hideGui) return;
        ModComponents.LegendaryInfo info = mc.player.getMainHandItem().get(ModComponents.LEGENDARY.get());
        if (info == null || !info.isWeapon()) return;
        HeroPayloads.HeroSummary hero = ClientHeroState.summary(info.hero());
        if (hero == null || hero.ability().isEmpty()) return;

        long left = ClientHeroState.cooldownLeft(info.hero(), mc.level.getGameTime());
        MutableComponent text = abilityName(hero.ability().get());
        if (left > 0) {
            text.withStyle(ChatFormatting.GRAY).append(Component.literal(String.format(" %.0fs", Math.ceil(left / 20.0))));
        } else {
            text.withStyle(ChatFormatting.GOLD).append(Component.literal(" [").append(KEY.getTranslatedKeyMessage())
                    .append("]").withStyle(ChatFormatting.YELLOW));
        }
        // Right of the hotbar (the offhand slot sits on the left by default).
        g.drawString(mc.font, text, g.guiWidth() / 2 + 98, g.guiHeight() - 15, 0xFFFFFF, true);
    }

    static MutableComponent abilityName(ResourceLocation type) {
        return Component.translatable("ability." + type.getNamespace() + "." + type.getPath());
    }

    private AbilityHud() {}
}
