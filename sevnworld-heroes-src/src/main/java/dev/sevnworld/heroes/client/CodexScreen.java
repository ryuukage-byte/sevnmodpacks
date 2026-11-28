package dev.sevnworld.heroes.client;

import dev.sevnworld.heroes.network.HeroPayloads;
import dev.sevnworld.heroes.registry.LegendaryItemRegistry;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * Legendary Codex: one page per hero (lore, passive, ability, set bonuses and the five items,
 * hidden until discovered) plus a page with the guaranteed reward journey.
 * Everything shown comes from server syncs; the Codex never changes game state.
 */
public class CodexScreen extends Screen {
    private static final int W = 340, H = 224, LIST_W = 92;
    /** Remembered between openings so the Codex reopens where the player left it. */
    private static int page = 0;

    private int left, top;

    public CodexScreen() {
        super(Component.translatable("screen.sevnworld_heroes.codex.title"));
    }

    @Override
    protected void init() {
        left = (width - W) / 2;
        top = (height - H) / 2;
        List<HeroPayloads.HeroSummary> heroes = ClientHeroState.heroes();
        if (page > heroes.size()) page = 0;
        for (int i = 0; i < heroes.size(); i++) {
            int index = i;
            ResourceLocation id = heroes.get(i).id();
            MutableComponent label = heroName(id).append(" " + found(id) + "/5");
            if (ClientHeroState.current().filter(id::equals).isPresent()) label = Component.literal("★ ").append(label);
            addRenderableWidget(Button.builder(label, b -> page = index)
                    .bounds(left + 6, top + 22 + i * 22, LIST_W - 6, 20).build());
        }
        addRenderableWidget(Button.builder(Component.translatable("screen.sevnworld_heroes.codex.rewards")
                        .withStyle(ChatFormatting.GOLD), b -> page = heroes.size())
                .bounds(left + 6, top + 22 + heroes.size() * 22 + 6, LIST_W - 6, 20).build());
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        g.drawCenteredString(font, title.copy().withStyle(ChatFormatting.BOLD), left + W / 2, top + 7, 0xFFD4AF37);
        int total = ClientHeroState.heroes().size() * 5;
        g.drawString(font, Component.translatable("screen.sevnworld_heroes.codex.progress", ClientHeroState.discovered.size(), total),
                left + W - 8 - font.width(Component.translatable("screen.sevnworld_heroes.codex.progress",
                        ClientHeroState.discovered.size(), total)), top + 7, 0xFF888888, false);

        List<HeroPayloads.HeroSummary> heroes = ClientHeroState.heroes();
        if (heroes.isEmpty()) {
            g.drawString(font, Component.translatable("screen.sevnworld_heroes.select.empty"), left + LIST_W + 10, top + 24, 0xFFFF5555);
            return;
        }
        if (page >= heroes.size()) renderRewards(g);
        else renderHero(g, heroes.get(page), mouseX, mouseY);
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        g.fill(left, top, left + W, top + H, 0xF01E1A24);
        g.fill(left, top, left + W, top + 2, 0xFFD4AF37);
        g.fill(left, top + H - 2, left + W, top + H, 0xFFD4AF37);
        g.fill(left + LIST_W + 2, top + 20, left + LIST_W + 3, top + H - 8, 0xFF5A5466);
    }

    private void renderHero(GuiGraphics g, HeroPayloads.HeroSummary hero, int mouseX, int mouseY) {
        int x = left + LIST_W + 10, y = top + 22, wrap = W - LIST_W - 18;
        int color = FastColor.ARGB32.opaque(hero.color());
        String key = "hero." + hero.id().getNamespace() + "." + hero.id().getPath();

        g.drawString(font, heroName(hero.id()).withStyle(ChatFormatting.BOLD), x, y, color, false);
        y += 12;
        y = wrapped(g, Component.translatable(key + ".desc"), x, y, wrap, 0xFFCCCCCC) + 4;

        // The five pieces: icon if discovered, a locked box otherwise.
        List<? extends net.neoforged.neoforge.registries.DeferredItem<? extends Item>> items =
                LegendaryItemRegistry.byHero().get(hero.id().getPath());
        Component hover = null;
        if (items != null) {
            for (int i = 0; i < items.size(); i++) {
                Item item = items.get(i).get();
                int ix = x + i * 22;
                boolean known = ClientHeroState.discovered.contains(BuiltInRegistries.ITEM.getKey(item));
                g.fill(ix, y, ix + 20, y + 20, known ? color : 0xFF3A3444);
                g.fill(ix + 1, y + 1, ix + 19, y + 19, 0xFF15121A);
                if (known) g.renderItem(new ItemStack(item), ix + 2, y + 2);
                else g.drawCenteredString(font, "?", ix + 10, y + 6, 0xFF5A5466);
                if (mouseX >= ix && mouseX < ix + 20 && mouseY >= y && mouseY < y + 20) {
                    hover = known ? new ItemStack(item).getHoverName()
                            : Component.translatable("screen.sevnworld_heroes.codex.unknown").withStyle(ChatFormatting.DARK_GRAY);
                }
            }
        }
        y += 26;

        g.drawString(font, Component.translatable("screen.sevnworld_heroes.select.passive").withStyle(ChatFormatting.GRAY), x, y, 0xFFFFFFFF, false);
        for (Component line : hero.passiveLines()) g.drawString(font, line, x + 90, y, 0xFF5555FF, false);
        y += 12;

        if (hero.ability().isPresent()) {
            ResourceLocation type = hero.ability().get();
            g.drawString(font, Component.translatable("screen.sevnworld_heroes.select.ability",
                    AbilityHud.abilityName(type).withStyle(ChatFormatting.GOLD)).withStyle(ChatFormatting.GRAY), x, y, 0xFFFFFFFF, false);
            y += 10;
            y = wrapped(g, Component.translatable("ability." + type.getNamespace() + "." + type.getPath() + ".desc"),
                    x + 4, y, wrap - 4, 0xFFAAAAAA) + 4;
        }

        g.drawString(font, Component.translatable("tooltip.sevnworld_heroes.set_bonus").withStyle(ChatFormatting.GRAY), x, y, 0xFFFFFFFF, false);
        y += 10;
        for (HeroPayloads.SetTier set : hero.sets()) {
            Component label = set.pieces() == HeroPayloads.SetTier.RESONANCE
                    ? Component.translatable("screen.sevnworld_heroes.codex.resonance")
                    : Component.translatable("tooltip.sevnworld_heroes.pieces", set.pieces());
            MutableComponent line = label.copy().withStyle(ChatFormatting.DARK_AQUA).append(" ");
            for (int i = 0; i < set.lines().size(); i++) {
                if (i > 0) line.append(Component.literal(", ").withStyle(ChatFormatting.DARK_GRAY));
                line.append(set.lines().get(i));
            }
            y = wrapped(g, line, x + 4, y, wrap - 4, 0xFFFFFFFF) + 1;
        }

        if (hover != null) g.renderTooltip(font, hover, mouseX, mouseY);
    }

    private void renderRewards(GuiGraphics g) {
        int x = left + LIST_W + 10, y = top + 22;
        g.drawString(font, Component.translatable("message.sevnworld_heroes.rewards.header").withStyle(ChatFormatting.GOLD), x, y, 0xFFFFFFFF, false);
        y += 14;
        for (HeroPayloads.RewardEntry reward : ClientHeroState.rewards) {
            boolean done = ClientHeroState.claimed.contains(reward.id());
            MutableComponent line = Component.literal(done ? "✔ " : "○ ")
                    .withStyle(done ? ChatFormatting.GREEN : ChatFormatting.DARK_GRAY)
                    .append(Component.translatable("reward." + reward.id().getNamespace() + "." + reward.id().getPath())
                            .withStyle(done ? ChatFormatting.GRAY : ChatFormatting.WHITE))
                    .append(Component.literal("  → ").withStyle(ChatFormatting.DARK_GRAY))
                    .append(Component.translatable("piece.sevnworld_heroes." + reward.piece()).withStyle(ChatFormatting.LIGHT_PURPLE));
            g.drawString(font, line, x, y, 0xFFFFFFFF, false);
            y += 14;
        }
        y += 6;
        Component note = ClientHeroState.current().isPresent()
                ? Component.translatable("screen.sevnworld_heroes.codex.rewards_note")
                : Component.translatable("message.sevnworld_heroes.rewards.no_hero");
        wrapped(g, note, x, y, W - LIST_W - 18, 0xFF888888);
    }

    private int wrapped(GuiGraphics g, Component text, int x, int y, int width, int color) {
        g.drawWordWrap(font, text, x, y, width, color);
        return y + font.wordWrapHeight(text, width);
    }

    private static int found(ResourceLocation hero) {
        var items = LegendaryItemRegistry.byHero().get(hero.getPath());
        if (items == null) return 0;
        int n = 0;
        for (var item : items) if (ClientHeroState.discovered.contains(BuiltInRegistries.ITEM.getKey(item.get()))) n++;
        return n;
    }

    private static MutableComponent heroName(ResourceLocation id) {
        return Component.translatable("hero." + id.getNamespace() + "." + id.getPath());
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (AbilityHud.CODEX_KEY.matches(keyCode, scanCode)) {
            onClose();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
