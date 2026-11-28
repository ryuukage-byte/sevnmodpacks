package dev.sevnworld.heroes.network;

import dev.sevnworld.heroes.SevnHeroes;
import io.netty.buffer.ByteBuf;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** All custom payloads. Client-to-server payloads only ever carry a request, never a result. */
public final class HeroPayloads {

    /** Set bonus tier as shown in tooltips: pieces 2/3/4, or {@link #RESONANCE}. */
    public record SetTier(int pieces, List<Component> lines) {
        public static final int RESONANCE = 5;
        public static final StreamCodec<RegistryFriendlyByteBuf, SetTier> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, SetTier::pieces,
                ComponentSerialization.STREAM_CODEC.apply(ByteBufCodecs.list()), SetTier::lines,
                SetTier::new);
    }

    public record HeroSummary(ResourceLocation id, int color, List<Component> passiveLines, List<SetTier> sets,
                              Optional<ResourceLocation> ability, int abilityCooldown) {
        public static final StreamCodec<RegistryFriendlyByteBuf, HeroSummary> STREAM_CODEC = StreamCodec.composite(
                ResourceLocation.STREAM_CODEC, HeroSummary::id,
                ByteBufCodecs.INT, HeroSummary::color,
                ComponentSerialization.STREAM_CODEC.apply(ByteBufCodecs.list()), HeroSummary::passiveLines,
                SetTier.STREAM_CODEC.apply(ByteBufCodecs.list()), HeroSummary::sets,
                ByteBufCodecs.optional(ResourceLocation.STREAM_CODEC), HeroSummary::ability,
                ByteBufCodecs.VAR_INT, HeroSummary::abilityCooldown,
                HeroSummary::new);
    }

    /** S2C: hero list for the selection screen (sent on join and on /reload). */
    public record SyncHeroes(List<HeroSummary> heroes) implements CustomPacketPayload {
        public static final Type<SyncHeroes> TYPE = new Type<>(SevnHeroes.id("sync_heroes"));
        public static final StreamCodec<RegistryFriendlyByteBuf, SyncHeroes> STREAM_CODEC = StreamCodec.composite(
                HeroSummary.STREAM_CODEC.apply(ByteBufCodecs.collection(ArrayList::new)), SyncHeroes::heroes,
                SyncHeroes::new);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** S2C: the receiving player's own hero. */
    public record PlayerHero(Optional<ResourceLocation> hero) implements CustomPacketPayload {
        public static final Type<PlayerHero> TYPE = new Type<>(SevnHeroes.id("player_hero"));
        public static final StreamCodec<ByteBuf, PlayerHero> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.optional(ResourceLocation.STREAM_CODEC), PlayerHero::hero,
                PlayerHero::new);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** S2C: open the hero selection screen. */
    public record OpenSelection() implements CustomPacketPayload {
        public static final OpenSelection INSTANCE = new OpenSelection();
        public static final Type<OpenSelection> TYPE = new Type<>(SevnHeroes.id("open_selection"));
        public static final StreamCodec<ByteBuf, OpenSelection> STREAM_CODEC = StreamCodec.unit(INSTANCE);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** C2S: "I would like to be this hero". The server validates and decides. */
    public record SelectHero(ResourceLocation hero) implements CustomPacketPayload {
        public static final Type<SelectHero> TYPE = new Type<>(SevnHeroes.id("select_hero"));
        public static final StreamCodec<ByteBuf, SelectHero> STREAM_CODEC = StreamCodec.composite(
                ResourceLocation.STREAM_CODEC, SelectHero::hero,
                SelectHero::new);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** C2S: "I pressed the ability key". Which ability and whether it may fire is the server's call. */
    public record UseAbility() implements CustomPacketPayload {
        public static final UseAbility INSTANCE = new UseAbility();
        public static final Type<UseAbility> TYPE = new Type<>(SevnHeroes.id("use_ability"));
        public static final StreamCodec<ByteBuf, UseAbility> STREAM_CODEC = StreamCodec.unit(INSTANCE);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** S2C: the ability of this hero's weapon is on cooldown for this many more ticks (HUD only). */
    public record AbilityCooldown(ResourceLocation hero, int ticks) implements CustomPacketPayload {
        public static final Type<AbilityCooldown> TYPE = new Type<>(SevnHeroes.id("ability_cooldown"));
        public static final StreamCodec<ByteBuf, AbilityCooldown> STREAM_CODEC = StreamCodec.composite(
                ResourceLocation.STREAM_CODEC, AbilityCooldown::hero,
                ByteBufCodecs.VAR_INT, AbilityCooldown::ticks,
                AbilityCooldown::new);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /**
     * S2C: what the open Legendary Forge needs. {@code status} is a LegendaryForgeMenu.Status
     * ordinal; {@code material} is the required stack (empty if none).
     */
    public record ForgeInfo(int containerId, int status, net.minecraft.world.item.ItemStack material, int levels)
            implements CustomPacketPayload {
        public static final Type<ForgeInfo> TYPE = new Type<>(SevnHeroes.id("forge_info"));
        public static final StreamCodec<RegistryFriendlyByteBuf, ForgeInfo> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, ForgeInfo::containerId,
                ByteBufCodecs.VAR_INT, ForgeInfo::status,
                net.minecraft.world.item.ItemStack.OPTIONAL_STREAM_CODEC, ForgeInfo::material,
                ByteBufCodecs.VAR_INT, ForgeInfo::levels,
                ForgeInfo::new);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    public record RewardEntry(ResourceLocation id, String piece) {
        public static final StreamCodec<ByteBuf, RewardEntry> STREAM_CODEC = StreamCodec.composite(
                ResourceLocation.STREAM_CODEC, RewardEntry::id,
                ByteBufCodecs.STRING_UTF8, RewardEntry::piece,
                RewardEntry::new);
    }

    /** S2C: Codex state. Display only; the server keeps the real record. */
    public record CodexSync(List<ResourceLocation> discovered, List<ResourceLocation> claimed, List<RewardEntry> rewards)
            implements CustomPacketPayload {
        public static final Type<CodexSync> TYPE = new Type<>(SevnHeroes.id("codex_sync"));
        public static final StreamCodec<ByteBuf, CodexSync> STREAM_CODEC = StreamCodec.composite(
                ResourceLocation.STREAM_CODEC.apply(ByteBufCodecs.list()), CodexSync::discovered,
                ResourceLocation.STREAM_CODEC.apply(ByteBufCodecs.list()), CodexSync::claimed,
                RewardEntry.STREAM_CODEC.apply(ByteBufCodecs.list()), CodexSync::rewards,
                CodexSync::new);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** S2C: open the Codex (from /hero codex). */
    public record OpenCodex() implements CustomPacketPayload {
        public static final OpenCodex INSTANCE = new OpenCodex();
        public static final Type<OpenCodex> TYPE = new Type<>(SevnHeroes.id("open_codex"));
        public static final StreamCodec<ByteBuf, OpenCodex> STREAM_CODEC = StreamCodec.unit(INSTANCE);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    /** S2C: play a one-shot PlayerAnimator animation on a player (broadcast to trackers + self). */
    public record PlayAnimation(int entityId, ResourceLocation animation, float speed) implements CustomPacketPayload {
        public static final Type<PlayAnimation> TYPE = new Type<>(SevnHeroes.id("play_animation"));
        public static final StreamCodec<ByteBuf, PlayAnimation> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, PlayAnimation::entityId,
                ResourceLocation.STREAM_CODEC, PlayAnimation::animation,
                ByteBufCodecs.FLOAT, PlayAnimation::speed,
                PlayAnimation::new);

        @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    }

    private HeroPayloads() {}
}
