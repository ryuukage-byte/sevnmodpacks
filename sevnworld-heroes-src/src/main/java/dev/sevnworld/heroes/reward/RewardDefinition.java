package dev.sevnworld.heroes.reward;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.List;
import java.util.Optional;
import net.minecraft.resources.ResourceLocation;

/**
 * A guaranteed reward, read from {@code data/<ns>/sevnworld_heroes/reward/<id>.json}.
 *
 * <pre>
 * { "order": 1,
 *   "trigger": { "type": "advancement", "advancement": "minecraft:story/mine_diamond" },
 *   "piece": "boots" }
 *
 * { "order": 3,
 *   "trigger": { "type": "kill", "entity": "minecraft:elder_guardian", "count": 1 },
 *   "piece": "weapon" }
 * </pre>
 *
 * {@code piece} gives that piece of the player's own hero set; {@code item} gives a fixed item
 * instead. Both trigger types are checked against saved state (advancement progress, kill
 * statistics), so a reward earned before choosing a hero is still granted after choosing.
 */
public record RewardDefinition(int order, Trigger trigger, String piece, Optional<ResourceLocation> item) {

    public static final List<String> PIECES = List.of("helmet", "chestplate", "leggings", "boots", "weapon");

    public record Trigger(String type, Optional<ResourceLocation> advancement, Optional<ResourceLocation> entity, int count) {
        private static final Codec<Trigger> RAW = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("type").forGetter(Trigger::type),
                ResourceLocation.CODEC.optionalFieldOf("advancement").forGetter(Trigger::advancement),
                ResourceLocation.CODEC.optionalFieldOf("entity").forGetter(Trigger::entity),
                Codec.intRange(1, 100000).optionalFieldOf("count", 1).forGetter(Trigger::count)
        ).apply(i, Trigger::new));

        public static final Codec<Trigger> CODEC = RAW.validate(t -> switch (t.type) {
            case "advancement" -> t.advancement.isPresent() ? DataResult.success(t)
                    : DataResult.error(() -> "advancement trigger needs \"advancement\"");
            case "kill" -> t.entity.isPresent() ? DataResult.success(t)
                    : DataResult.error(() -> "kill trigger needs \"entity\"");
            default -> DataResult.error(() -> "unknown trigger type " + t.type + " (advancement, kill)");
        });
    }

    private static final Codec<RewardDefinition> RAW = RecordCodecBuilder.create(i -> i.group(
            Codec.INT.optionalFieldOf("order", 0).forGetter(RewardDefinition::order),
            Trigger.CODEC.fieldOf("trigger").forGetter(RewardDefinition::trigger),
            Codec.STRING.optionalFieldOf("piece", "weapon").forGetter(RewardDefinition::piece),
            ResourceLocation.CODEC.optionalFieldOf("item").forGetter(RewardDefinition::item)
    ).apply(i, RewardDefinition::new));

    public static final Codec<RewardDefinition> CODEC = RAW.validate(r ->
            r.item.isPresent() || PIECES.contains(r.piece) ? DataResult.success(r)
                    : DataResult.error(() -> "piece must be one of " + PIECES + ", got " + r.piece));
}
