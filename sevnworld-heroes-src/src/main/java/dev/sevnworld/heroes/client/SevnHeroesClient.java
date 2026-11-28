package dev.sevnworld.heroes.client;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.network.HeroPayloads;
import dev.sevnworld.heroes.registry.LegendaryItemRegistry;
import dev.sevnworld.heroes.registry.ModComponents;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.component.DyedItemColor;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/** Client-only entry point: never constructed on a dedicated server. */
@Mod(value = SevnHeroes.MODID, dist = Dist.CLIENT)
public final class SevnHeroesClient {

    public SevnHeroesClient(IEventBus modBus) {
        modBus.addListener(SevnHeroesClient::itemColors);
        modBus.addListener(SevnHeroesClient::setup);
        modBus.addListener((RegisterKeyMappingsEvent e) -> { e.register(AbilityHud.KEY); e.register(AbilityHud.CODEX_KEY); });
        modBus.addListener((RegisterGuiLayersEvent e) ->
                e.registerAbove(VanillaGuiLayers.HOTBAR, SevnHeroes.id("ability_hud"), AbilityHud::render));
        modBus.addListener((net.neoforged.neoforge.client.event.RegisterMenuScreensEvent e) ->
                e.register(dev.sevnworld.heroes.registry.ModMenus.LEGENDARY_FORGE.get(), LegendaryForgeScreen::new));
        NeoForge.EVENT_BUS.addListener(SevnHeroesClient::tooltip);
        NeoForge.EVENT_BUS.addListener(AbilityHud::onClientTick);
    }

    /** Tints the leather-based placeholder armor icons with the hero colour (layer 0 only). */
    private static void itemColors(RegisterColorHandlersEvent.Item event) {
        Item[] armor = LegendaryItemRegistry.armor().stream().map(h -> (Item) h.get()).toArray(Item[]::new);
        event.register((stack, tint) -> tint == 0
                ? FastColor.ARGB32.opaque(DyedItemColor.getOrDefault(stack, 0xFFFFFF)) : -1, armor);
    }

    /** Bow draw animation: vanilla only registers these predicates for minecraft:bow. */
    private static void setup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> LegendaryItemRegistry.all().stream().map(h -> (Item) h.get())
                .filter(i -> i instanceof BowItem).forEach(bow -> {
                    ItemProperties.register(bow, ResourceLocation.withDefaultNamespace("pull"), (stack, level, entity, seed) ->
                            entity == null || entity.getUseItem() != stack ? 0.0F
                                    : (stack.getUseDuration(entity) - entity.getUseItemRemainingTicks()) / 20.0F);
                    ItemProperties.register(bow, ResourceLocation.withDefaultNamespace("pulling"), (stack, level, entity, seed) ->
                            entity != null && entity.isUsingItem() && entity.getUseItem() == stack ? 1.0F : 0.0F);
                }));
    }

    private static void tooltip(ItemTooltipEvent event) {
        ModComponents.LegendaryInfo info = event.getItemStack().get(ModComponents.LEGENDARY.get());
        if (info == null) return;
        String tier = ModComponents.LegendaryInfo.TIER_KEYS[info.tier()];
        List<Component> lines = event.getToolTip();
        Component heroName = Component.translatable("hero." + info.hero().getNamespace() + "." + info.hero().getPath());
        int worn = wornPieces(info.hero());

        int at = Math.min(1, lines.size());
        lines.add(at, Component.translatable("tooltip.sevnworld_heroes.set_count", heroName, worn)
                .withStyle(ChatFormatting.GRAY));
        lines.add(at, Component.translatable("tooltip.sevnworld_heroes.tier." + tier).withStyle(ChatFormatting.LIGHT_PURPLE));

        HeroPayloads.HeroSummary hero = ClientHeroState.summary(info.hero());
        if (hero == null) return;

        if (info.isWeapon() && hero.ability().isPresent()) {
            ResourceLocation type = hero.ability().get();
            lines.add(Component.empty());
            lines.add(Component.translatable("tooltip.sevnworld_heroes.ability", AbilityHud.abilityName(type),
                    AbilityHud.KEY.getTranslatedKeyMessage()).withStyle(ChatFormatting.GOLD));
            lines.add(Component.translatable("ability." + type.getNamespace() + "." + type.getPath() + ".desc")
                    .withStyle(ChatFormatting.GRAY));
            lines.add(Component.translatable("tooltip.sevnworld_heroes.cooldown",
                    String.format("%.0f", hero.abilityCooldown() / 20.0)).withStyle(ChatFormatting.DARK_GRAY));
        }

        lines.add(Component.empty());
        lines.add(Component.translatable("tooltip.sevnworld_heroes.set_bonus").withStyle(ChatFormatting.GRAY));
        boolean resonance = worn >= 4 && holdsWeapon(info.hero()) && ClientHeroState.current().filter(info.hero()::equals).isPresent();
        for (HeroPayloads.SetTier set : hero.sets()) {
            boolean active = set.pieces() == HeroPayloads.SetTier.RESONANCE ? resonance : worn >= set.pieces();
            Component label = set.pieces() == HeroPayloads.SetTier.RESONANCE
                    ? Component.translatable("tooltip.sevnworld_heroes.resonance")
                    : Component.translatable("tooltip.sevnworld_heroes.pieces", set.pieces());
            lines.add(label.copy().withStyle(active ? ChatFormatting.GREEN : ChatFormatting.DARK_GRAY));
            for (Component line : set.lines()) {
                lines.add(Component.literal("  ").append(active ? line : line.copy().withStyle(ChatFormatting.DARK_GRAY)));
            }
        }
    }

    private static int wornPieces(ResourceLocation hero) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) return 0;
        int n = 0;
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            if (slot.getType() != EquipmentSlot.Type.HUMANOID_ARMOR) continue;
            ModComponents.LegendaryInfo info = player.getItemBySlot(slot).get(ModComponents.LEGENDARY.get());
            if (info != null && !info.isWeapon() && info.hero().equals(hero)) n++;
        }
        return n;
    }

    private static boolean holdsWeapon(ResourceLocation hero) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) return false;
        ModComponents.LegendaryInfo info = player.getMainHandItem().get(ModComponents.LEGENDARY.get());
        return info != null && info.isWeapon() && info.hero().equals(hero);
    }
}
