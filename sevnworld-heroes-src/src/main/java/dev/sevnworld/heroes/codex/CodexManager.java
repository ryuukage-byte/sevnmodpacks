package dev.sevnworld.heroes.codex;

import dev.sevnworld.heroes.data.HeroPlayerData;
import dev.sevnworld.heroes.network.HeroPayloads;
import dev.sevnworld.heroes.registry.ModAttachments;
import dev.sevnworld.heroes.registry.ModComponents;
import dev.sevnworld.heroes.reward.RewardRegistry;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Phase 7: Codex discovery. An item counts as discovered the first time it is in the player's
 * inventory, however it got there (reward, trade, chest, creative). Discovery is permanent even
 * after the item is traded away.
 */
public final class CodexManager {
    private static final int SCAN_INTERVAL = 40;

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        if ((player.tickCount + player.getId()) % SCAN_INTERVAL != 0) return; // spread players over ticks
        scan(player);
    }

    public static void scan(ServerPlayer player) {
        HeroPlayerData next = player.getData(ModAttachments.HERO_DATA);
        List<ItemStack> fresh = new ArrayList<>();
        var inv = player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack stack = inv.getItem(i);
            if (stack.isEmpty() || !stack.has(ModComponents.LEGENDARY.get())) continue;
            ResourceLocation id = BuiltInRegistries.ITEM.getKey(stack.getItem());
            if (next.discovered().contains(id)) continue;
            next = next.withDiscovered(id);
            fresh.add(stack);
        }
        if (fresh.isEmpty()) return;
        player.setData(ModAttachments.HERO_DATA, next);
        for (ItemStack stack : fresh) {
            player.sendSystemMessage(Component.translatable("message.sevnworld_heroes.codex.new", stack.getDisplayName())
                    .withStyle(ChatFormatting.AQUA));
        }
        player.level().playSound(null, player.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1.0f, 1.0f);
        sync(player);
    }

    /** Sends discovered items, claimed rewards and the reward list (display only). */
    public static void sync(ServerPlayer player) {
        HeroPlayerData data = player.getData(ModAttachments.HERO_DATA);
        List<HeroPayloads.RewardEntry> rewards = new ArrayList<>();
        RewardRegistry.all().forEach((id, def) -> rewards.add(new HeroPayloads.RewardEntry(id, def.piece())));
        PacketDistributor.sendToPlayer(player, new HeroPayloads.CodexSync(
                List.copyOf(data.discovered()), List.copyOf(data.claimedRewards()), rewards));
    }

    private CodexManager() {}
}
