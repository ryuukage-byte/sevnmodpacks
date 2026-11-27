package dev.sevnworld.heroes.registry;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.sevnworld.heroes.SevnHeroes;
import io.netty.buffer.ByteBuf;
import java.util.function.Supplier;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModComponents {
    public static final DeferredRegister<DataComponentType<?>> REGISTER =
            DeferredRegister.create(Registries.DATA_COMPONENT_TYPE, SevnHeroes.MODID);

    /**
     * Identity of a Legendary Equipment stack. It lives on the item, so it travels with the item
     * when traded, dropped or stored, and the tier (phase 6) stays attached to the equipment.
     *
     * @param hero  owning hero set, e.g. sevnworld_heroes:knight
     * @param piece helmet / chestplate / leggings / boots / weapon
     * @param tier  0 Legendary, 1 Awakened, 2 Ascended, 3 Transcendent
     */
    public record LegendaryInfo(ResourceLocation hero, String piece, int tier) {
        public static final String[] TIER_KEYS = {"legendary", "awakened", "ascended", "transcendent"};

        public static final Codec<LegendaryInfo> CODEC = RecordCodecBuilder.create(i -> i.group(
                ResourceLocation.CODEC.fieldOf("hero").forGetter(LegendaryInfo::hero),
                Codec.STRING.fieldOf("piece").forGetter(LegendaryInfo::piece),
                Codec.intRange(0, TIER_KEYS.length - 1).optionalFieldOf("tier", 0).forGetter(LegendaryInfo::tier)
        ).apply(i, LegendaryInfo::new));

        public static final StreamCodec<ByteBuf, LegendaryInfo> STREAM_CODEC = StreamCodec.composite(
                ResourceLocation.STREAM_CODEC, LegendaryInfo::hero,
                ByteBufCodecs.STRING_UTF8, LegendaryInfo::piece,
                ByteBufCodecs.VAR_INT, LegendaryInfo::tier,
                LegendaryInfo::new);

        public boolean isWeapon() {
            return piece.equals("weapon");
        }
    }

    public static final Supplier<DataComponentType<LegendaryInfo>> LEGENDARY = REGISTER.register("legendary",
            () -> DataComponentType.<LegendaryInfo>builder()
                    .persistent(LegendaryInfo.CODEC)
                    .networkSynchronized(LegendaryInfo.STREAM_CODEC)
                    .build());

    private ModComponents() {}
}
