package dev.sevnworld.heroes.reward;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.mojang.serialization.JsonOps;
import dev.sevnworld.heroes.SevnHeroes;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleJsonResourceReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

/** Reward definitions, reloaded with datapacks and kept sorted by {@code order}. */
public final class RewardRegistry extends SimpleJsonResourceReloadListener {
    private static final Gson GSON = new GsonBuilder().create();
    private static volatile Map<ResourceLocation, RewardDefinition> rewards = Map.of();
    private static volatile Set<ResourceLocation> killTargets = Set.of();

    public RewardRegistry() {
        super(GSON, "sevnworld_heroes/reward");
    }

    @Override
    protected void apply(Map<ResourceLocation, JsonElement> files, ResourceManager manager, ProfilerFiller profiler) {
        Map<ResourceLocation, RewardDefinition> parsed = new LinkedHashMap<>();
        files.forEach((id, json) -> RewardDefinition.CODEC.parse(JsonOps.INSTANCE, json)
                .resultOrPartial(err -> SevnHeroes.LOG.error("Bad reward {}: {}", id, err))
                .ifPresent(def -> parsed.put(id, def)));
        Map<ResourceLocation, RewardDefinition> sorted = new LinkedHashMap<>();
        parsed.entrySet().stream()
                .sorted(Comparator.comparingInt((Map.Entry<ResourceLocation, RewardDefinition> e) -> e.getValue().order())
                        .thenComparing(e -> e.getKey().toString()))
                .forEach(e -> sorted.put(e.getKey(), e.getValue()));
        rewards = java.util.Collections.unmodifiableMap(sorted);
        killTargets = sorted.values().stream().filter(r -> r.trigger().type().equals("kill"))
                .map(r -> r.trigger().entity().orElseThrow()).collect(Collectors.toUnmodifiableSet());
        SevnHeroes.LOG.info("Loaded {} legendary rewards", rewards.size());
    }

    public static Map<ResourceLocation, RewardDefinition> all() {
        return rewards;
    }

    /** Entity types some kill reward cares about; deaths of anything else are ignored cheaply. */
    public static Set<ResourceLocation> killTargets() {
        return killTargets;
    }
}
