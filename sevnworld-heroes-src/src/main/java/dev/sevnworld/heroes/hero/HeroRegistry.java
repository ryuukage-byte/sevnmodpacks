package dev.sevnworld.heroes.hero;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.mojang.serialization.JsonOps;
import dev.sevnworld.heroes.SevnHeroes;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleJsonResourceReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

/**
 * Server-side registry of hero definitions, reloaded with datapacks (/reload works).
 * Only hero IDs that also exist in {@link HeroCatalog} are accepted, so a JSON file can never
 * introduce a hero whose equipment items do not exist.
 */
public final class HeroRegistry extends SimpleJsonResourceReloadListener {
    private static final Gson GSON = new GsonBuilder().create();
    private static volatile Map<ResourceLocation, HeroDefinition> heroes = Map.of();

    public HeroRegistry() {
        super(GSON, "sevnworld_heroes/hero");
    }

    @Override
    protected void apply(Map<ResourceLocation, JsonElement> files, ResourceManager manager, ProfilerFiller profiler) {
        Map<ResourceLocation, HeroDefinition> loaded = new LinkedHashMap<>();
        // Keep catalog order so every screen and command lists heroes the same way.
        for (HeroCatalog.Entry entry : HeroCatalog.HEROES) {
            ResourceLocation id = SevnHeroes.id(entry.id());
            JsonElement json = files.get(id);
            if (json == null) {
                SevnHeroes.LOG.warn("Hero '{}' has no definition file; it will have no passives", id);
                loaded.put(id, new HeroDefinition(entry.color(), java.util.List.of()));
                continue;
            }
            HeroDefinition.CODEC.parse(JsonOps.INSTANCE, json)
                    .resultOrPartial(err -> SevnHeroes.LOG.error("Bad hero definition {}: {}", id, err))
                    .ifPresent(def -> loaded.put(id, def));
        }
        files.keySet().stream().filter(id -> !loaded.containsKey(id))
                .forEach(id -> SevnHeroes.LOG.warn("Ignoring hero '{}': not in HeroCatalog (no equipment items)", id));
        heroes = Collections.unmodifiableMap(loaded);
        SevnHeroes.LOG.info("Loaded {} heroes", heroes.size());
    }

    public static Map<ResourceLocation, HeroDefinition> all() {
        return heroes;
    }

    public static Optional<HeroDefinition> get(ResourceLocation id) {
        return Optional.ofNullable(heroes.get(id));
    }
}
