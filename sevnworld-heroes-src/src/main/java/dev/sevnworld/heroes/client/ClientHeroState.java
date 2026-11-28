package dev.sevnworld.heroes.client;

import dev.sevnworld.heroes.network.HeroPayloads;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.resources.ResourceLocation;

/** What the client knows. Display only: nothing here is trusted by the server. */
public final class ClientHeroState {
    static List<HeroPayloads.HeroSummary> heroes = List.of();
    static Optional<ResourceLocation> current = Optional.empty();
    /** hero -> client game time when its ability is ready. */
    static final Map<ResourceLocation, Long> cooldownEnd = new HashMap<>();

    static java.util.Set<ResourceLocation> discovered = java.util.Set.of();
    static java.util.Set<ResourceLocation> claimed = java.util.Set.of();
    static List<HeroPayloads.RewardEntry> rewards = List.of();

    public static List<HeroPayloads.HeroSummary> heroes() { return heroes; }
    public static Optional<ResourceLocation> current() { return current; }

    public static HeroPayloads.HeroSummary summary(ResourceLocation hero) {
        for (HeroPayloads.HeroSummary s : heroes) if (s.id().equals(hero)) return s;
        return null;
    }

    public static long cooldownLeft(ResourceLocation hero, long now) {
        return Math.max(0L, cooldownEnd.getOrDefault(hero, 0L) - now);
    }

    private ClientHeroState() {}
}
