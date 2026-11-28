package dev.sevnworld.heroes.reward;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.data.HeroPlayerData;
import dev.sevnworld.heroes.hero.HeroCatalog;
import dev.sevnworld.heroes.registry.LegendaryItemRegistry;
import dev.sevnworld.heroes.registry.ModAttachments;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import net.minecraft.ChatFormatting;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.TickTask;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.stats.Stats;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/**
 * Phase 5: guaranteed rewards.
 *
 * <p>Every trigger is a question about saved state ("is this advancement done?", "has this
 * player killed N of these?"), never about a single event. That is what makes the rewards
 * guaranteed: a missed event, a crash, or choosing a hero late only delays the reward until the
 * next check. The claimed set in {@link HeroPlayerData} is what makes them single-claim.
 */
public final class RewardManager {

    /** Grants every reward the player has earned and not yet claimed. Server thread only. */
    public static void checkAll(ServerPlayer player) {
        Optional<ResourceLocation> hero = player.getData(ModAttachments.HERO_DATA).hero();
        if (hero.isEmpty()) return; // piece rewards need a hero; they are granted once one is chosen
        for (Map.Entry<ResourceLocation, RewardDefinition> e : RewardRegistry.all().entrySet()) {
            if (player.getData(ModAttachments.HERO_DATA).claimedRewards().contains(e.getKey())) continue;
            if (!isEarned(player, e.getValue().trigger())) continue;
            grant(player, hero.get(), e.getKey(), e.getValue());
        }
    }

    public static boolean isEarned(ServerPlayer player, RewardDefinition.Trigger trigger) {
        return switch (trigger.type()) {
            case "advancement" -> {
                AdvancementHolder holder = player.server.getAdvancements().get(trigger.advancement().orElseThrow());
                yield holder != null && player.getAdvancements().getOrStartProgress(holder).isDone();
            }
            case "kill" -> BuiltInRegistries.ENTITY_TYPE.getOptional(trigger.entity().orElseThrow())
                    .map(type -> player.getStats().getValue(Stats.ENTITY_KILLED.get(type)) >= trigger.count())
                    .orElse(false);
            default -> false;
        };
    }

    private static void grant(ServerPlayer player, ResourceLocation hero, ResourceLocation rewardId, RewardDefinition def) {
        Optional<Item> item = resolve(hero, def);
        if (item.isEmpty()) {
            // Not marked as claimed, so fixing the JSON and running /reload still pays it out.
            SevnHeroes.LOG.error("Reward {} points to an item that does not exist", rewardId);
            return;
        }
        ItemStack stack = new ItemStack(item.get());
        ResourceLocation itemId = BuiltInRegistries.ITEM.getKey(item.get());

        // Claim first, give second: if anything below throws, the player can never get it twice.
        HeroPlayerData data = player.getData(ModAttachments.HERO_DATA);
        player.setData(ModAttachments.HERO_DATA, data.withClaimed(rewardId).withDiscovered(itemId));
        Component shown = stack.getDisplayName();
        ItemHandlerHelper.giveItemToPlayer(player, stack);

        player.sendSystemMessage(Component.translatable("message.sevnworld_heroes.reward.got",
                shown, milestoneName(rewardId).withStyle(ChatFormatting.YELLOW)).withStyle(ChatFormatting.LIGHT_PURPLE));
        player.level().playSound(null, player.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE,
                SoundSource.PLAYERS, 0.8f, 1.0f);
        Component broadcast = Component.translatable("message.sevnworld_heroes.reward.broadcast",
                player.getDisplayName(), shown).withStyle(ChatFormatting.GRAY);
        player.server.getPlayerList().getPlayers().stream().filter(p -> p != player)
                .forEach(p -> p.sendSystemMessage(broadcast));
        dev.sevnworld.heroes.codex.CodexManager.sync(player);
        SevnHeroes.LOG.info("{} claimed reward {} ({})", player.getGameProfile().getName(), rewardId, itemId);
    }

    private static Optional<Item> resolve(ResourceLocation hero, RewardDefinition def) {
        if (def.item().isPresent()) return BuiltInRegistries.ITEM.getOptional(def.item().get());
        var set = LegendaryItemRegistry.byHero().get(hero.getPath());
        if (set == null) return Optional.empty();
        int index = def.piece().equals("weapon") ? HeroCatalog.ARMOR_PIECES.size() : HeroCatalog.ARMOR_PIECES.indexOf(def.piece());
        return index < 0 ? Optional.empty() : Optional.of(set.get(index).get());
    }

    public static net.minecraft.network.chat.MutableComponent milestoneName(ResourceLocation rewardId) {
        return Component.translatable("reward." + rewardId.getNamespace() + "." + rewardId.getPath());
    }

    /** Resets claims (admin). Already handed-out items stay where they are. */
    public static void resetClaims(ServerPlayer player) {
        player.setData(ModAttachments.HERO_DATA, player.getData(ModAttachments.HERO_DATA).withoutClaims());
        dev.sevnworld.heroes.codex.CodexManager.sync(player);
    }

    /**
     * Kill statistics are awarded inside LivingEntity#die after this event fires, so the check
     * runs as a server task right after the current one.
     */
    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        ResourceLocation type = EntityType.getKey(event.getEntity().getType());
        if (!RewardRegistry.killTargets().contains(type)) return;
        Set<ServerPlayer> players = new LinkedHashSet<>();
        Entity source = event.getSource().getEntity();
        if (source instanceof ServerPlayer p) players.add(p);
        if (event.getEntity().getKillCredit() instanceof ServerPlayer p) players.add(p);
        for (ServerPlayer p : players) {
            p.server.tell(new TickTask(p.server.getTickCount(), () -> {
                if (!p.hasDisconnected()) checkAll(p);
            }));
        }
    }

    public static List<Map.Entry<ResourceLocation, RewardDefinition>> list() {
        return List.copyOf(RewardRegistry.all().entrySet());
    }

    private RewardManager() {}
}
