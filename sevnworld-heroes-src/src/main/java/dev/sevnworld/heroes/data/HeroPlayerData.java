package dev.sevnworld.heroes.data;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import net.minecraft.resources.ResourceLocation;

/**
 * Persistent per-player hero state, stored as a NeoForge Data Attachment (copied on death,
 * saved with the player file, so it survives logout, death and server restarts).
 *
 * <ul>
 *   <li>{@code hero} - selected hero, empty until the player chooses.</li>
 *   <li>{@code claimedRewards} - reward source IDs already claimed (phase 5 uses this to block
 *       double claims).</li>
 *   <li>{@code discovered} - Legendary items this player has ever held. Discovery is permanent,
 *       ownership is not (phase 7 Codex).</li>
 * </ul>
 *
 * Immutable: every change produces a new instance that is set back on the player.
 */
public record HeroPlayerData(Optional<ResourceLocation> hero,
                             Set<ResourceLocation> claimedRewards,
                             Set<ResourceLocation> discovered) {

    public static final HeroPlayerData EMPTY = new HeroPlayerData(Optional.empty(), Set.of(), Set.of());

    public static final Codec<HeroPlayerData> CODEC = RecordCodecBuilder.create(i -> i.group(
            ResourceLocation.CODEC.optionalFieldOf("hero").forGetter(HeroPlayerData::hero),
            ResourceLocation.CODEC.listOf().xmap(Set::copyOf, List::copyOf)
                    .optionalFieldOf("claimed_rewards", Set.of()).forGetter(HeroPlayerData::claimedRewards),
            ResourceLocation.CODEC.listOf().xmap(Set::copyOf, List::copyOf)
                    .optionalFieldOf("discovered", Set.of()).forGetter(HeroPlayerData::discovered)
    ).apply(i, HeroPlayerData::new));

    public HeroPlayerData withHero(Optional<ResourceLocation> newHero) {
        return new HeroPlayerData(newHero, claimedRewards, discovered);
    }

    public HeroPlayerData withClaimed(ResourceLocation rewardId) {
        Set<ResourceLocation> next = new HashSet<>(claimedRewards);
        next.add(rewardId);
        return new HeroPlayerData(hero, Set.copyOf(next), discovered);
    }

    public HeroPlayerData withoutClaims() {
        return new HeroPlayerData(hero, Set.of(), discovered);
    }

    public HeroPlayerData withDiscovered(ResourceLocation itemId) {
        if (discovered.contains(itemId)) return this;
        Set<ResourceLocation> next = new HashSet<>(discovered);
        next.add(itemId);
        return new HeroPlayerData(hero, claimedRewards, Set.copyOf(next));
    }
}
