package dev.sevnworld.heroes.registry;

import com.mojang.serialization.Codec;
import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.data.HeroPlayerData;
import java.util.Map;
import java.util.function.Supplier;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

public final class ModAttachments {
    public static final DeferredRegister<AttachmentType<?>> REGISTER =
            DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, SevnHeroes.MODID);

    /** Survives death (copyOnDeath) and is saved with the player (serialize). */
    public static final Supplier<AttachmentType<HeroPlayerData>> HERO_DATA = REGISTER.register("hero_data",
            () -> AttachmentType.builder(() -> HeroPlayerData.EMPTY)
                    .serialize(HeroPlayerData.CODEC)
                    .copyOnDeath()
                    .build());

    /**
     * Ability cooldowns: hero id -> game time when the ability is ready again. Saved and copied
     * on death so relogging or dying never resets a cooldown.
     */
    public static final Supplier<AttachmentType<Map<ResourceLocation, Long>>> COOLDOWNS = REGISTER.register("cooldowns",
            () -> AttachmentType.<Map<ResourceLocation, Long>>builder(() -> Map.of())
                    .serialize(Codec.unboundedMap(ResourceLocation.CODEC, Codec.LONG))
                    .copyOnDeath()
                    .build());

    /** Transient cache of the last computed set-bonus state (not saved: modifiers are not either). */
    public static final Supplier<AttachmentType<String>> SET_STATE = REGISTER.register("set_state",
            () -> AttachmentType.builder(() -> "").build());

    private ModAttachments() {}
}
