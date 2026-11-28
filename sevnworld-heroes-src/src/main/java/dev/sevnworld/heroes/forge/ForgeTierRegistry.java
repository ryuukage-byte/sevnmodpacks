package dev.sevnworld.heroes.forge;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.registry.ModComponents;
import java.util.Map;
import java.util.TreeMap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleJsonResourceReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;
import net.minecraft.world.item.Item;

/**
 * Upgrade costs, read from {@code data/<ns>/sevnworld_heroes/forge_tier/<name>.json}:
 *
 * <pre>{ "tier": 1, "material": "minecraft:netherite_ingot", "count": 1, "levels": 10 }</pre>
 *
 * {@code tier} is the tier the item is upgraded <em>to</em> (1 Awakened, 2 Ascended,
 * 3 Transcendent). Only the server reads this; the forge screen gets the cost in a payload.
 */
public final class ForgeTierRegistry extends SimpleJsonResourceReloadListener {
    private static final Gson GSON = new GsonBuilder().create();
    private static volatile Map<Integer, Cost> costs = Map.of();

    public record Cost(int tier, Item material, int count, int levels) {
        public static final Codec<Cost> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.intRange(1, ModComponents.LegendaryInfo.TIER_KEYS.length - 1).fieldOf("tier").forGetter(Cost::tier),
                BuiltInRegistries.ITEM.byNameCodec().fieldOf("material").forGetter(Cost::material),
                Codec.intRange(1, 64).optionalFieldOf("count", 1).forGetter(Cost::count),
                Codec.intRange(0, 1000).optionalFieldOf("levels", 0).forGetter(Cost::levels)
        ).apply(i, Cost::new));
    }

    public ForgeTierRegistry() {
        super(GSON, "sevnworld_heroes/forge_tier");
    }

    @Override
    protected void apply(Map<ResourceLocation, JsonElement> files, ResourceManager manager, ProfilerFiller profiler) {
        Map<Integer, Cost> loaded = new TreeMap<>();
        files.forEach((id, json) -> Cost.CODEC.parse(JsonOps.INSTANCE, json)
                .resultOrPartial(err -> SevnHeroes.LOG.error("Bad forge tier {}: {}", id, err))
                .ifPresent(cost -> {
                    if (loaded.put(cost.tier(), cost) != null) SevnHeroes.LOG.warn("Forge tier {} defined twice ({})", cost.tier(), id);
                }));
        costs = java.util.Collections.unmodifiableMap(loaded);
        SevnHeroes.LOG.info("Loaded {} forge upgrade tiers", costs.size());
    }

    /** Cost to reach {@code targetTier}, or null if that upgrade is not defined. */
    public static Cost costFor(int targetTier) {
        return costs.get(targetTier);
    }
}
