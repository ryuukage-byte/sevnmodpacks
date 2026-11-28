package dev.sevnworld.heroes.client.anim;

import dev.kosmx.playerAnim.api.IPlayable;
import dev.kosmx.playerAnim.api.firstPerson.FirstPersonMode;
import dev.kosmx.playerAnim.api.layered.IActualAnimation;
import dev.kosmx.playerAnim.api.layered.IAnimation;
import dev.kosmx.playerAnim.api.layered.ModifierLayer;
import dev.kosmx.playerAnim.api.layered.modifier.AbstractFadeModifier;
import dev.kosmx.playerAnim.api.layered.modifier.SpeedModifier;
import dev.kosmx.playerAnim.core.util.Ease;
import dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess;
import dev.kosmx.playerAnim.minecraftApi.PlayerAnimationFactory;
import dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry;
import dev.sevnworld.heroes.SevnHeroes;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.fml.ModList;

/**
 * Safe bridge to PlayerAnimationLib 2.0.4.
 *
 * <p>Uses 3 non-conflicting priority layers:
 * <ul>
 *   <li>{@code movement} (priority 250): base locomotion & class run/fall styles — sits below
 *       Better Combat (~1000-2000) and Combat Roll (~1000) so swings and dodge rolls seamlessly override it.</li>
 *   <li>{@code stance} (priority 450): hero weapon ready posture — sits above movement and below Better Combat attacks.</li>
 *   <li>{@code ability} (priority 2500): one-shot signature ability cast animations synced across multiplayer.</li>
 * </ul>
 */
public final class HeroAnimationBridge {
    private static final boolean LOADED = ModList.get().isLoaded("playeranimator");

    public static boolean isAvailable() {
        return LOADED;
    }

    public static void registerLayers() {
        if (!LOADED) {
            SevnHeroes.LOG.info("PlayerAnimator not present; skipping custom movement & ability animations.");
            return;
        }
        Impl.registerLayers();
    }

    public static void playMovement(AbstractClientPlayer player, ResourceLocation animId, int fadeTicks, float speed) {
        if (LOADED) Impl.play(player, Impl.LAYER_MOVEMENT, animId, fadeTicks, speed);
    }

    public static void clearMovement(AbstractClientPlayer player, int fadeTicks) {
        if (LOADED) Impl.clear(player, Impl.LAYER_MOVEMENT, fadeTicks);
    }

    public static void setMovementSpeed(AbstractClientPlayer player, float speed) {
        if (LOADED) Impl.setSpeed(player, Impl.LAYER_MOVEMENT, speed);
    }

    public static void playStance(AbstractClientPlayer player, ResourceLocation animId, int fadeTicks) {
        if (LOADED) Impl.play(player, Impl.LAYER_STANCE, animId, fadeTicks, 1.0f);
    }

    public static void clearStance(AbstractClientPlayer player, int fadeTicks) {
        if (LOADED) Impl.clear(player, Impl.LAYER_STANCE, fadeTicks);
    }

    public static void playAbility(AbstractClientPlayer player, ResourceLocation animId, float speed) {
        if (LOADED) Impl.play(player, Impl.LAYER_ABILITY, animId, 2, speed);
    }

    /** Inner holder so PlayerAnimator classes are never linked when the optional mod is absent. */
    private static final class Impl {
        static final ResourceLocation LAYER_MOVEMENT = SevnHeroes.id("movement");
        static final ResourceLocation LAYER_STANCE = SevnHeroes.id("stance");
        static final ResourceLocation LAYER_ABILITY = SevnHeroes.id("ability");

        static final class SpeedLayer extends ModifierLayer<IAnimation> {
            final SpeedModifier speedModifier;

            SpeedLayer() {
                super();
                this.speedModifier = new SpeedModifier(1.0f);
                this.addModifierBefore(this.speedModifier);
            }
        }

        static void registerLayers() {
            PlayerAnimationFactory.ANIMATION_DATA_FACTORY.registerFactory(LAYER_MOVEMENT, 250, p -> new SpeedLayer());
            PlayerAnimationFactory.ANIMATION_DATA_FACTORY.registerFactory(LAYER_STANCE, 450, p -> new SpeedLayer());
            PlayerAnimationFactory.ANIMATION_DATA_FACTORY.registerFactory(LAYER_ABILITY, 2500, p -> new SpeedLayer());
            SevnHeroes.LOG.info("Registered SevnWorld PlayerAnimator layers (movement=250, stance=450, ability=2500).");
        }

        private static SpeedLayer layerOf(AbstractClientPlayer player, ResourceLocation layerId) {
            IAnimation anim = PlayerAnimationAccess.getPlayerAssociatedData(player).get(layerId);
            return anim instanceof SpeedLayer sl ? sl : null;
        }

        static void play(AbstractClientPlayer player, ResourceLocation layerId, ResourceLocation animId, int fadeTicks, float speed) {
            SpeedLayer layer = layerOf(player, layerId);
            if (layer == null) return;
            IPlayable playable = PlayerAnimationRegistry.getAnimation(animId);
            if (playable == null) return;
            IActualAnimation<?> anim = playable.playAnimation();
            if (anim == null) return;
            anim.setFirstPersonMode(FirstPersonMode.VANILLA);
            layer.speedModifier.speed = speed;
            if (fadeTicks > 0) {
                layer.replaceAnimationWithFade(AbstractFadeModifier.standardFadeIn(fadeTicks, Ease.INOUTSINE), anim);
            } else {
                layer.setAnimation(anim);
            }
        }

        static void clear(AbstractClientPlayer player, ResourceLocation layerId, int fadeTicks) {
            SpeedLayer layer = layerOf(player, layerId);
            if (layer == null || layer.getAnimation() == null) return;
            layer.speedModifier.speed = 1.0f;
            if (fadeTicks > 0) {
                layer.replaceAnimationWithFade(AbstractFadeModifier.standardFadeIn(fadeTicks, Ease.INOUTSINE), null);
            } else {
                layer.setAnimation(null);
            }
        }

        static void setSpeed(AbstractClientPlayer player, ResourceLocation layerId, float speed) {
            SpeedLayer layer = layerOf(player, layerId);
            if (layer != null) {
                layer.speedModifier.speed = speed;
            }
        }
    }

    private HeroAnimationBridge() {}
}
