package dev.sevnworld.heroes.client.anim;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.registry.ModComponents;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/**
 * Evaluates movement and weapon-stance animations for every visible player (local and remote)
 * on each client tick. Automatically yields to vanilla poses when riding, flying, sleeping,
 * climbing, or swimming.
 */
public final class HeroAnimationController {

    private static final ResourceLocation MOVE_IDLE = SevnHeroes.id("move_idle");
    private static final ResourceLocation MOVE_WALK = SevnHeroes.id("move_walk");
    private static final ResourceLocation MOVE_SPRINT = SevnHeroes.id("move_sprint");
    private static final ResourceLocation MOVE_SPRINT_HEAVY = SevnHeroes.id("move_sprint_heavy");
    private static final ResourceLocation MOVE_SPRINT_AGILE = SevnHeroes.id("move_sprint_agile");
    private static final ResourceLocation MOVE_SPRINT_ARCANE = SevnHeroes.id("move_sprint_arcane");
    private static final ResourceLocation MOVE_JUMP = SevnHeroes.id("move_jump");
    private static final ResourceLocation MOVE_FALL = SevnHeroes.id("move_fall");
    private static final ResourceLocation MOVE_FALL_ARCANE = SevnHeroes.id("move_fall_arcane");
    private static final ResourceLocation MOVE_LAND = SevnHeroes.id("move_land");
    private static final ResourceLocation MOVE_CROUCH_IDLE = SevnHeroes.id("move_crouch_idle");
    private static final ResourceLocation MOVE_CROUCH_WALK = SevnHeroes.id("move_crouch_walk");

    private static final class PlayerState {
        ResourceLocation activeMove;
        ResourceLocation activeStance;
        boolean wasOnGround = true;
        float airPeakFall = 0.0f;
        int landTicks = 0;
        double prevX, prevY, prevZ;
        boolean initialized = false;
    }

    private static final Map<UUID, PlayerState> STATES = new HashMap<>();

    public static void onClientTick(ClientTickEvent.Post event) {
        if (!HeroAnimationBridge.isAvailable()) return;
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null || mc.isPaused()) return;

        Set<UUID> seen = new HashSet<>();
        for (AbstractClientPlayer player : level.players()) {
            UUID id = player.getUUID();
            seen.add(id);
            updatePlayer(player, STATES.computeIfAbsent(id, k -> new PlayerState()));
        }
        if (STATES.size() > seen.size()) {
            STATES.keySet().retainAll(seen);
        }
    }

    private static void updatePlayer(AbstractClientPlayer player, PlayerState st) {
        if (!st.initialized) {
            st.prevX = player.getX();
            st.prevY = player.getY();
            st.prevZ = player.getZ();
            st.wasOnGround = player.onGround();
            st.initialized = true;
            return;
        }

        double dx = player.getX() - st.prevX;
        double dy = player.getY() - st.prevY;
        double dz = player.getZ() - st.prevZ;
        st.prevX = player.getX();
        st.prevY = player.getY();
        st.prevZ = player.getZ();

        // Yield cleanly to vanilla poses when player is in special vehicle/environment states.
        boolean yieldAll = !player.isAlive()
                || player.isSpectator()
                || player.isPassenger()
                || player.isFallFlying()
                || player.isSleeping()
                || player.onClimbable()
                || player.isInWater()
                || player.isVisuallySwimming()
                || player.getAbilities().flying;

        if (yieldAll) {
            if (st.activeMove != null) {
                HeroAnimationBridge.clearMovement(player, 4);
                st.activeMove = null;
            }
            if (st.activeStance != null) {
                HeroAnimationBridge.clearStance(player, 4);
                st.activeStance = null;
            }
            st.wasOnGround = player.onGround();
            st.airPeakFall = 0.0f;
            st.landTicks = 0;
            return;
        }

        // Compute horizontal speed using both position delta (works for remote players) and deltaMovement.
        Vec3 vel = player.getDeltaMovement();
        double horizPos = Math.hypot(dx, dz);
        double horizVel = Math.hypot(vel.x, vel.z);
        double horizSpeed = Math.max(horizPos, horizVel);
        double vertVel = Math.abs(dy) > 0.001 ? dy : vel.y;

        boolean onGround = player.onGround();
        if (!onGround) {
            if (vertVel < 0) {
                st.airPeakFall += (float) (-vertVel);
            }
        } else {
            if (!st.wasOnGround && st.airPeakFall > 1.15f) {
                st.landTicks = 7;
            }
            st.airPeakFall = 0.0f;
        }
        st.wasOnGround = onGround;

        String styleHero = detectStyleHero(player);

        // 1. Determine desired movement animation + playback speed
        ResourceLocation desiredMove;
        int fadeTicks = 4;
        float speed = 1.0f;

        if (st.landTicks > 0) {
            st.landTicks--;
            desiredMove = MOVE_LAND;
            fadeTicks = 2;
        } else if (!onGround) {
            if (vertVel > 0.06) {
                desiredMove = MOVE_JUMP;
                fadeTicks = 2;
            } else {
                desiredMove = "mage".equals(styleHero) ? MOVE_FALL_ARCANE : MOVE_FALL;
                fadeTicks = 4;
            }
        } else if (player.isCrouching()) {
            if (horizSpeed > 0.025) {
                desiredMove = MOVE_CROUCH_WALK;
                speed = Mth.clamp((float) (horizSpeed / 0.075), 0.75f, 1.5f);
            } else {
                desiredMove = MOVE_CROUCH_IDLE;
            }
        } else if (player.isSprinting() || horizSpeed > 0.22) {
            desiredMove = switch (styleHero) {
                case "berserker", "paladin" -> MOVE_SPRINT_HEAVY;
                case "mage" -> MOVE_SPRINT_ARCANE;
                case "ranger", "rogue" -> MOVE_SPRINT_AGILE;
                default -> MOVE_SPRINT;
            };
            speed = Mth.clamp((float) (horizSpeed / 0.26), 0.85f, 1.45f);
            fadeTicks = 3;
        } else if (horizSpeed > 0.03) {
            desiredMove = MOVE_WALK;
            speed = Mth.clamp((float) (horizSpeed / 0.16), 0.70f, 1.45f);
            fadeTicks = 4;
        } else {
            desiredMove = MOVE_IDLE;
            fadeTicks = 6;
        }

        if (!desiredMove.equals(st.activeMove)) {
            HeroAnimationBridge.playMovement(player, desiredMove, fadeTicks, speed);
            st.activeMove = desiredMove;
        } else {
            HeroAnimationBridge.setMovementSpeed(player, speed);
        }

        // 2. Determine hero weapon stance layer (auto-pauses when using bow/shield/eating or swinging)
        ResourceLocation desiredStance = null;
        if (!player.isUsingItem() && !player.swinging && st.landTicks == 0) {
            ModComponents.LegendaryInfo weapon = player.getMainHandItem().get(ModComponents.LEGENDARY.get());
            if (weapon != null && weapon.isWeapon()) {
                desiredStance = SevnHeroes.id("stance_" + weapon.hero().getPath());
            }
        }

        if (desiredStance != null) {
            if (!desiredStance.equals(st.activeStance)) {
                HeroAnimationBridge.playStance(player, desiredStance, 4);
                st.activeStance = desiredStance;
            }
        } else if (st.activeStance != null) {
            HeroAnimationBridge.clearStance(player, 3);
            st.activeStance = null;
        }
    }

    /** Picks movement flavour from held Legendary weapon first, then dominant worn Legendary armor. */
    private static String detectStyleHero(AbstractClientPlayer player) {
        ModComponents.LegendaryInfo weapon = player.getMainHandItem().get(ModComponents.LEGENDARY.get());
        if (weapon != null && weapon.isWeapon()) {
            return weapon.hero().getPath();
        }
        ModComponents.LegendaryInfo chest = player.getItemBySlot(EquipmentSlot.CHEST).get(ModComponents.LEGENDARY.get());
        if (chest != null) {
            return chest.hero().getPath();
        }
        ModComponents.LegendaryInfo head = player.getItemBySlot(EquipmentSlot.HEAD).get(ModComponents.LEGENDARY.get());
        if (head != null) {
            return head.hero().getPath();
        }
        return "default";
    }

    private HeroAnimationController() {}
}
