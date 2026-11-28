package dev.sevnworld.heroes.hero;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.registry.ModAttachments;
import dev.sevnworld.heroes.registry.ModComponents;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingEquipmentChangeEvent;

/**
 * Phase 4: set bonuses (2/3/4 pieces, cumulative) and Resonance (4 pieces + matching
 * signature weapon in the main hand + that hero chosen).
 *
 * <p>Recomputed whenever equipment changes. A short "signature" of what is worn is cached in a
 * transient attachment so switching hotbar slots between two unrelated items costs nothing.
 */
public final class SetBonusHandler {
    private static final String PREFIX = "set_bonus/";

    /** What a player is wearing, as far as Legendary sets are concerned. */
    public record Worn(Map<ResourceLocation, Integer> pieces, Optional<ResourceLocation> weapon) {
        public int count(ResourceLocation hero) {
            return pieces.getOrDefault(hero, 0);
        }
    }

    public static Worn worn(Player player) {
        Map<ResourceLocation, Integer> pieces = new TreeMap<>();
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            if (slot.getType() != EquipmentSlot.Type.HUMANOID_ARMOR) continue;
            ModComponents.LegendaryInfo info = player.getItemBySlot(slot).get(ModComponents.LEGENDARY.get());
            if (info != null && !info.isWeapon()) pieces.merge(info.hero(), 1, Integer::sum);
        }
        Optional<ResourceLocation> weapon = Optional.ofNullable(player.getMainHandItem().get(ModComponents.LEGENDARY.get()))
                .filter(ModComponents.LegendaryInfo::isWeapon)
                .map(ModComponents.LegendaryInfo::hero);
        return new Worn(pieces, weapon);
    }

    public static boolean hasResonance(Player player, ResourceLocation hero, Worn worn) {
        return worn.count(hero) >= 4
                && worn.weapon().filter(hero::equals).isPresent()
                && player.getData(ModAttachments.HERO_DATA).hero().filter(hero::equals).isPresent();
    }

    public static boolean hasResonance(Player player, ResourceLocation hero) {
        return hasResonance(player, hero, worn(player));
    }

    /** @param force rebuild even if nothing changed (after /reload or a hero change). */
    public static void refresh(ServerPlayer player, boolean force) {
        Worn worn = worn(player);
        Optional<ResourceLocation> resonating = worn.pieces().keySet().stream()
                .filter(hero -> hasResonance(player, hero, worn)).findFirst();
        String signature = worn.pieces() + "|" + worn.weapon().map(ResourceLocation::toString).orElse("-")
                + "|" + resonating.map(ResourceLocation::toString).orElse("-");
        String previous = player.getData(ModAttachments.SET_STATE);
        if (!force && signature.equals(previous)) return;
        player.setData(ModAttachments.SET_STATE, signature);

        Modifiers.removePrefixed(player, PREFIX);
        worn.pieces().forEach((hero, count) -> HeroRegistry.get(hero).ifPresent(def -> {
            def.setBonuses().forEach((needed, mods) -> {
                if (count >= needed) addAll(player, hero.getPath() + "/" + needed, mods);
            });
            if (resonating.filter(hero::equals).isPresent()) {
                def.resonance().ifPresent(r -> addAll(player, hero.getPath() + "/resonance", r.modifiers()));
            }
        }));

        // Tell the player the moment Resonance switches on; it is the payoff of the whole set.
        if (resonating.isPresent() && !previous.endsWith("|" + resonating.get())) {
            player.displayClientMessage(Component.translatable("message.sevnworld_heroes.resonance_on",
                    HeroSelectionManager.heroName(resonating.get())).withStyle(ChatFormatting.LIGHT_PURPLE), true);
            player.level().playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE,
                    SoundSource.PLAYERS, 1.0f, 1.2f);
            QuestHooks.complete(player, QuestHooks.RESONANCE);
        }
    }

    private static void addAll(Player player, String path, List<HeroDefinition.Passive> mods) {
        for (int i = 0; i < mods.size(); i++) {
            Modifiers.add(player, SevnHeroes.id(PREFIX + path + "/" + i), mods.get(i));
        }
    }

    /** Server only: LivingEntity#detectEquipmentUpdates runs on the logical server. */
    @SubscribeEvent
    public static void onEquipmentChange(LivingEquipmentChangeEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) refresh(player, false);
    }

    private SetBonusHandler() {}
}
