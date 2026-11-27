package dev.sevnworld.heroes.hero;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;

/**
 * One hero, as read from {@code data/<ns>/sevnworld_heroes/hero/<id>.json}.
 *
 * <pre>
 * {
 *   "color": "#B8C4D6",
 *   "passives":    [ { "attribute": "minecraft:generic.armor", "amount": 0.08, "operation": "add_multiplied_total" } ],
 *   "set_bonuses": { "2": [ ...modifiers ], "3": [ ... ], "4": [ ... ] },
 *   "resonance":   { "modifiers": [ ... ], "cooldown_multiplier": 0.75 },
 *   "ability":     { "type": "sevnworld_heroes:bulwark", "cooldown": 400, "power": 1.0 }
 * }
 * </pre>
 *
 * Set bonuses are cumulative: wearing 4 pieces gives the 2, 3 and 4 piece bonuses. Resonance
 * needs all 4 pieces, the matching signature weapon in the main hand, and that hero chosen.
 */
public record HeroDefinition(int color, List<Passive> passives, Map<Integer, List<Passive>> setBonuses,
                             Optional<Resonance> resonance, Optional<Ability> ability) {

    public HeroDefinition(int color, List<Passive> passives) {
        this(color, passives, Map.of(), Optional.empty(), Optional.empty());
    }

    /** One attribute modifier. Used for passives, set bonuses and resonance alike. */
    public record Passive(Holder<Attribute> attribute, double amount, AttributeModifier.Operation operation) {
        public static final Codec<Passive> CODEC = RecordCodecBuilder.create(i -> i.group(
                Attribute.CODEC.fieldOf("attribute").forGetter(Passive::attribute),
                Codec.DOUBLE.fieldOf("amount").forGetter(Passive::amount),
                AttributeModifier.Operation.CODEC.optionalFieldOf("operation", AttributeModifier.Operation.ADD_VALUE)
                        .forGetter(Passive::operation)
        ).apply(i, Passive::new));
    }

    public record Resonance(List<Passive> modifiers, double cooldownMultiplier) {
        public static final Codec<Resonance> CODEC = RecordCodecBuilder.create(i -> i.group(
                Passive.CODEC.listOf().optionalFieldOf("modifiers", List.of()).forGetter(Resonance::modifiers),
                Codec.doubleRange(0.1, 1.0).optionalFieldOf("cooldown_multiplier", 1.0).forGetter(Resonance::cooldownMultiplier)
        ).apply(i, Resonance::new));
    }

    /** Signature weapon ability; {@code type} is a key in HeroAbilities, cooldown is in ticks. */
    public record Ability(ResourceLocation type, int cooldown, double power) {
        public static final Codec<Ability> CODEC = RecordCodecBuilder.create(i -> i.group(
                ResourceLocation.CODEC.fieldOf("type").forGetter(Ability::type),
                Codec.intRange(0, 72000).optionalFieldOf("cooldown", 200).forGetter(Ability::cooldown),
                Codec.doubleRange(0.1, 10.0).optionalFieldOf("power", 1.0).forGetter(Ability::power)
        ).apply(i, Ability::new));
    }

    private static final Codec<Integer> HEX_COLOR = Codec.STRING.xmap(
            s -> Integer.parseInt(s.startsWith("#") ? s.substring(1) : s, 16),
            c -> String.format("#%06X", c));

    /** JSON object keys are strings, so "2"/"3"/"4" are parsed and range-checked here. */
    private static final Codec<Integer> PIECE_COUNT = Codec.STRING.comapFlatMap(s -> {
        try {
            int n = Integer.parseInt(s);
            return n >= 1 && n <= 4 ? DataResult.success(n) : DataResult.error(() -> "piece count must be 1-4: " + s);
        } catch (NumberFormatException e) {
            return DataResult.error(() -> "piece count is not a number: " + s);
        }
    }, String::valueOf);

    public static final Codec<HeroDefinition> CODEC = RecordCodecBuilder.create(i -> i.group(
            HEX_COLOR.optionalFieldOf("color", 0xFFFFFF).forGetter(HeroDefinition::color),
            Passive.CODEC.listOf().optionalFieldOf("passives", List.of()).forGetter(HeroDefinition::passives),
            Codec.unboundedMap(PIECE_COUNT, Passive.CODEC.listOf())
                    .<Map<Integer, List<Passive>>>xmap(TreeMap::new, m -> m)
                    .optionalFieldOf("set_bonuses", Map.of()).forGetter(HeroDefinition::setBonuses),
            Resonance.CODEC.optionalFieldOf("resonance").forGetter(HeroDefinition::resonance),
            Ability.CODEC.optionalFieldOf("ability").forGetter(HeroDefinition::ability)
    ).apply(i, HeroDefinition::new));
}
