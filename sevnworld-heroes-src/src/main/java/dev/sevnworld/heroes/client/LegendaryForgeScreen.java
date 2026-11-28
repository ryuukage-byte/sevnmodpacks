package dev.sevnworld.heroes.client;

import dev.sevnworld.heroes.forge.LegendaryForgeMenu;
import dev.sevnworld.heroes.network.HeroPayloads;
import dev.sevnworld.heroes.registry.ModComponents;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/**
 * Forge screen, drawn with plain fills (no texture file needed while the art is placeholder).
 * What it says about cost and status comes from the server's ForgeInfo payload.
 */
public class LegendaryForgeScreen extends AbstractContainerScreen<LegendaryForgeMenu> {
    private static HeroPayloads.ForgeInfo info;

    public LegendaryForgeScreen(LegendaryForgeMenu menu, Inventory inv, Component title) {
        super(menu, inv, title);
        imageWidth = 176;
        imageHeight = 166;
        inventoryLabelY = imageHeight - 94;
    }

    public static void receive(HeroPayloads.ForgeInfo payload) {
        if (Minecraft.getInstance().player != null
                && Minecraft.getInstance().player.containerMenu.containerId == payload.containerId()) {
            info = payload;
        }
    }

    @Override
    protected void init() {
        super.init();
        info = null;
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x = leftPos, y = topPos;
        g.fill(x, y, x + imageWidth, y + imageHeight, 0xFF1E1A24);            // dark panel
        g.fill(x + 1, y + 1, x + imageWidth - 1, y + imageHeight - 1, 0xFF2E2838);
        g.fill(x + 1, y + 1, x + imageWidth - 1, y + 3, 0xFFD4AF37);          // gold trim
        for (Slot slot : menu.slots) {
            int sx = x + slot.x - 1, sy = y + slot.y - 1;
            boolean forge = slot.index <= LegendaryForgeMenu.RESULT;
            g.fill(sx, sy, sx + 18, sy + 18, forge ? 0xFFD4AF37 : 0xFF5A5466);
            g.fill(sx + 1, sy + 1, sx + 17, sy + 17, 0xFF15121A);
        }
        // "+" between equipment and material, arrow towards the result
        g.drawString(font, "+", x + 56, y + 51, 0xFFD4AF37, false);
        g.drawString(font, "→", x + 107, y + 51, 0xFFD4AF37, false);
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        g.drawString(font, title, titleLabelX, titleLabelY, 0xFFD4AF37, false);
        g.drawString(font, playerInventoryTitle, inventoryLabelX, inventoryLabelY, 0xFFAAAAAA, false);

        ItemStack equipment = menu.getSlot(LegendaryForgeMenu.EQUIPMENT).getItem();
        ModComponents.LegendaryInfo legendary = equipment.get(ModComponents.LEGENDARY.get());
        if (legendary != null && legendary.tier() + 1 < ModComponents.LegendaryInfo.TIER_KEYS.length) {
            Component from = Component.translatable("tooltip.sevnworld_heroes.tier." + ModComponents.LegendaryInfo.TIER_KEYS[legendary.tier()]);
            Component to = Component.translatable("tooltip.sevnworld_heroes.tier." + ModComponents.LegendaryInfo.TIER_KEYS[legendary.tier() + 1]);
            g.drawString(font, Component.empty().append(from).append(" → ").append(to), 8, 18, 0xFFE0C8FF, false);
        }

        if (info == null) return;
        LegendaryForgeMenu.Status status = LegendaryForgeMenu.Status.values()[info.status()];
        Component line = switch (status) {
            case EMPTY -> Component.translatable("screen.sevnworld_heroes.forge.empty").withStyle(ChatFormatting.GRAY);
            case READY -> cost().withStyle(ChatFormatting.GREEN);
            case NEED_MATERIAL, NEED_LEVELS -> cost().withStyle(ChatFormatting.RED);
            case MAX_TIER -> Component.translatable("screen.sevnworld_heroes.forge.max").withStyle(ChatFormatting.LIGHT_PURPLE);
            case NOT_LEGENDARY -> Component.translatable("screen.sevnworld_heroes.forge.not_legendary").withStyle(ChatFormatting.RED);
            case NO_RECIPE -> Component.translatable("screen.sevnworld_heroes.forge.no_recipe").withStyle(ChatFormatting.RED);
        };
        g.drawString(font, line, 8, 30, 0xFFFFFF, false);
        if (status == LegendaryForgeMenu.Status.NEED_LEVELS) {
            g.drawString(font, Component.translatable("screen.sevnworld_heroes.forge.need_levels")
                    .withStyle(ChatFormatting.RED), 8, 68, 0xFFFFFF, false);
        }
    }

    private net.minecraft.network.chat.MutableComponent cost() {
        return Component.translatable("screen.sevnworld_heroes.forge.cost",
                info.material().getCount(), info.material().getHoverName(), info.levels());
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        renderTooltip(g, mouseX, mouseY);
    }
}
