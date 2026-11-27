package dev.sevnworld.heroes.client;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.network.HeroPayloads;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Hero picker: hero buttons on the left, details of the highlighted hero on the right, and a
 * confirm button. The choice is permanent, so it takes two clicks (pick, then confirm).
 * Closing the screen is allowed; /hero reopens it.
 */
public class HeroSelectionScreen extends Screen {
    private static final int LIST_W = 120;
    private static final int ROW_H = 22;

    private ResourceLocation highlighted;
    private Button confirm;

    public HeroSelectionScreen() {
        super(Component.translatable("screen.sevnworld_heroes.select.title"));
    }

    @Override
    protected void init() {
        List<HeroPayloads.HeroSummary> heroes = ClientHeroState.heroes();
        int top = Math.max(40, height / 2 - heroes.size() * ROW_H / 2);
        int left = width / 2 - 170;
        for (int i = 0; i < heroes.size(); i++) {
            ResourceLocation id = heroes.get(i).id();
            addRenderableWidget(Button.builder(name(id), b -> {
                highlighted = id;
                confirm.active = true;
            }).bounds(left, top + i * ROW_H, LIST_W, 20).build());
        }
        confirm = addRenderableWidget(Button.builder(
                        Component.translatable("screen.sevnworld_heroes.select.confirm").withStyle(ChatFormatting.GOLD),
                        b -> {
                            if (highlighted != null) PacketDistributor.sendToServer(new HeroPayloads.SelectHero(highlighted));
                        })
                .bounds(width / 2 - 30, height - 40, 200, 20).build());
        confirm.active = highlighted != null;
        if (heroes.isEmpty()) confirm.active = false;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        g.drawCenteredString(font, title.copy().withStyle(ChatFormatting.BOLD), width / 2, 15, 0xFFFFFF);
        g.drawCenteredString(font, Component.translatable("screen.sevnworld_heroes.select.subtitle")
                .withStyle(ChatFormatting.GRAY), width / 2, 27, 0xFFFFFF);

        int x = width / 2 - 30;
        int y = Math.max(40, height / 2 - ClientHeroState.heroes().size() * ROW_H / 2);
        if (ClientHeroState.heroes().isEmpty()) {
            g.drawString(font, Component.translatable("screen.sevnworld_heroes.select.empty"), x, y, 0xFF5555);
            return;
        }
        if (highlighted == null) {
            g.drawWordWrap(font, Component.translatable("screen.sevnworld_heroes.select.pick"), x, y, 200, 0xAAAAAA);
            return;
        }
        HeroPayloads.HeroSummary hero = ClientHeroState.heroes().stream()
                .filter(h -> h.id().equals(highlighted)).findFirst().orElse(null);
        if (hero == null) return;

        int color = FastColor.ARGB32.opaque(hero.color());
        g.fill(x - 6, y - 2, x - 3, y + 120, color);
        g.drawString(font, name(hero.id()).withStyle(ChatFormatting.BOLD), x, y, color);
        y += 14;
        g.drawWordWrap(font, Component.translatable("hero." + hero.id().getNamespace() + "." + hero.id().getPath() + ".desc"),
                x, y, 200, 0xDDDDDD);
        y += font.wordWrapHeight(Component.translatable("hero." + hero.id().getNamespace() + "." + hero.id().getPath() + ".desc"), 200) + 8;
        g.drawString(font, Component.translatable("screen.sevnworld_heroes.select.passive").withStyle(ChatFormatting.GRAY), x, y, 0xFFFFFF);
        y += 11;
        for (Component line : hero.passiveLines()) {
            g.drawString(font, line, x + 4, y, 0x5555FF);
            y += 10;
        }
        if (hero.ability().isPresent()) {
            ResourceLocation type = hero.ability().get();
            y += 4;
            g.drawString(font, Component.translatable("screen.sevnworld_heroes.select.ability",
                    AbilityHud.abilityName(type).withStyle(ChatFormatting.GOLD)).withStyle(ChatFormatting.GRAY), x, y, 0xFFFFFF);
            y += 11;
            Component desc = Component.translatable("ability." + type.getNamespace() + "." + type.getPath() + ".desc");
            g.drawWordWrap(font, desc, x + 4, y, 196, 0xBBBBBB);
            y += font.wordWrapHeight(desc, 196);
        }
        y += 6;
        g.drawWordWrap(font, Component.translatable("screen.sevnworld_heroes.select.note").withStyle(ChatFormatting.DARK_GRAY),
                x, y, 200, 0x777777);
    }

    private static net.minecraft.network.chat.MutableComponent name(ResourceLocation id) {
        return Component.translatable("hero." + id.getNamespace() + "." + id.getPath());
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    static ResourceLocation heroId(String path) {
        return SevnHeroes.id(path);
    }
}
