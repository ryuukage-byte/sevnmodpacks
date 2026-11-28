package dev.sevnworld.heroes.ability;

import dev.sevnworld.heroes.SevnHeroes;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * The seven signature weapon abilities. Hero JSON picks one by id ({@code ability.type}) and
 * tunes it with {@code power}, which scales damage, healing and durations.
 *
 * <p>All of this runs on the server. Damage uses vanilla damage types so the hero passives
 * apply naturally: Arcane Bolt is magic (Mage bonus), Volley arrows are projectiles (Ranger
 * bonus), Entangle grants Regeneration (Druid bonus), Consecration heals (Paladin bonus).
 */
public final class HeroAbilities {

    @FunctionalInterface
    public interface HeroAbility {
        /** @return true if the ability fired and the cooldown should start. */
        boolean use(ServerPlayer player, ItemStack weapon, double power);
    }

    private static final Map<ResourceLocation, HeroAbility> TYPES = Map.of(
            SevnHeroes.id("bulwark"), HeroAbilities::bulwark,
            SevnHeroes.id("arcane_bolt"), HeroAbilities::arcaneBolt,
            SevnHeroes.id("shadowstep"), HeroAbilities::shadowstep,
            SevnHeroes.id("volley"), HeroAbilities::volley,
            SevnHeroes.id("consecration"), HeroAbilities::consecration,
            SevnHeroes.id("bloodrage"), HeroAbilities::bloodrage,
            SevnHeroes.id("entangle"), HeroAbilities::entangle);

    public static HeroAbility get(ResourceLocation type) {
        return TYPES.get(type);
    }

    // Knight: absorb a hit, then shove everything hostile away.
    private static boolean bulwark(ServerPlayer p, ItemStack weapon, double power) {
        p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, ticks(120, power), 1));
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, ticks(80, power), 0));
        for (LivingEntity e : enemies(p, 4.5)) {
            e.knockback(1.25 * power, p.getX() - e.getX(), p.getZ() - e.getZ());
            e.hurtMarked = true;
        }
        ring(p, ParticleTypes.END_ROD, 2.2, 0.9);
        ring(p, ParticleTypes.CRIT, 3.6, 0.4);
        ring(p, ParticleTypes.SOUL_FIRE_FLAME, 3.0, 0.2);
        sound(p, SoundEvents.SHIELD_BLOCK, 0.8f);
        sound(p, SoundEvents.BELL_RESONATE, 1.3f);
        return true;
    }

    // Mage: instant magic beam, 24 blocks, first living thing in the line takes the hit.
    private static boolean arcaneBolt(ServerPlayer p, ItemStack weapon, double power) {
        double range = 24.0;
        Vec3 eye = p.getEyePosition();
        Vec3 look = p.getViewVector(1.0f);
        Vec3 end = p.level().clip(new ClipContext(eye, eye.add(look.scale(range)),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p)).getLocation();
        AABB box = p.getBoundingBox().expandTowards(look.scale(range)).inflate(1.0);
        EntityHitResult hit = ProjectileUtil.getEntityHitResult(p, eye, end, box,
                e -> e instanceof LivingEntity && e.isPickable() && !e.isSpectator(), eye.distanceToSqr(end));
        Vec3 stop = hit != null ? hit.getLocation() : end;

        ServerLevel level = p.serverLevel();
        ring(p, ParticleTypes.PORTAL, 1.8, 0.2);
        ring(p, ParticleTypes.WITCH, 2.4, 0.15);
        double length = eye.distanceTo(stop);
        for (double d = 1.0; d < length; d += 0.4) {
            Vec3 at = eye.add(look.scale(d));
            level.sendParticles(ParticleTypes.WITCH, at.x, at.y, at.z, 1, 0.05, 0.05, 0.05, 0);
            if (((int) (d * 2.5)) % 2 == 0) {
                level.sendParticles(ParticleTypes.END_ROD, at.x, at.y, at.z, 1, 0, 0, 0, 0);
            }
        }
        if (hit != null) {
            Entity target = hit.getEntity();
            target.hurt(p.damageSources().indirectMagic(p, p), (float) (8.0 * power));
            level.sendParticles(ParticleTypes.ENCHANTED_HIT, stop.x, stop.y, stop.z, 24, 0.4, 0.4, 0.4, 0.25);
            level.sendParticles(ParticleTypes.WITCH, stop.x, stop.y, stop.z, 18, 0.5, 0.5, 0.5, 0.1);
        }
        sound(p, SoundEvents.EVOKER_CAST_SPELL, 1.4f);
        return true;
    }

    // Rogue: dash in the facing direction, then vanish briefly.
    private static boolean shadowstep(ServerPlayer p, ItemStack weapon, double power) {
        Vec3 dir = Vec3.directionFromRotation(0.0f, p.getYRot()).scale(1.6 * power);
        p.setDeltaMovement(dir.x, 0.3, dir.z);
        p.hurtMarked = true; // sends the new velocity to the client
        p.fallDistance = 0.0f;
        p.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, ticks(60, power), 0, false, false, true));
        p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, ticks(60, power), 1, false, false, true));
        p.serverLevel().sendParticles(ParticleTypes.LARGE_SMOKE, p.getX(), p.getY() + 1.0, p.getZ(), 24, 0.35, 0.5, 0.35, 0.03);
        p.serverLevel().sendParticles(ParticleTypes.PORTAL, p.getX(), p.getY() + 0.9, p.getZ(), 20, 0.4, 0.5, 0.4, 0.15);
        sound(p, SoundEvents.ENDERMAN_TELEPORT, 1.4f);
        return true;
    }

    // Ranger: five critical arrows in a fan. Arrows cannot be picked up (no free ammo).
    private static boolean volley(ServerPlayer p, ItemStack weapon, double power) {
        for (int i = -2; i <= 2; i++) {
            Arrow arrow = new Arrow(p.level(), p, new ItemStack(Items.ARROW), weapon.copy());
            arrow.pickup = AbstractArrow.Pickup.CREATIVE_ONLY;
            arrow.setCritArrow(true);
            arrow.setBaseDamage(arrow.getBaseDamage() * power);
            arrow.shootFromRotation(p, p.getXRot(), p.getYRot() + i * 6.0f, 0.0f, 3.0f, 1.0f);
            p.level().addFreshEntity(arrow);
        }
        Vec3 fwd = p.getViewVector(1.0f);
        p.serverLevel().sendParticles(ParticleTypes.SWEEP_ATTACK,
                p.getX() + fwd.x * 1.4, p.getY() + 1.3 + fwd.y * 1.0, p.getZ() + fwd.z * 1.4, 1, 0, 0, 0, 0);
        ring(p, ParticleTypes.HAPPY_VILLAGER, 2.0, 1.1);
        sound(p, SoundEvents.ARROW_SHOOT, 0.9f);
        return true;
    }

    // Paladin: heal everyone nearby, burn the undead, sting other monsters.
    private static boolean consecration(ServerPlayer p, ItemStack weapon, double power) {
        double radius = 6.0;
        for (Player ally : allies(p, radius)) ally.heal((float) (6.0 * power));
        for (LivingEntity e : enemies(p, radius)) {
            boolean undead = e.getType().is(EntityTypeTags.UNDEAD);
            e.hurt(p.damageSources().indirectMagic(p, p), (float) ((undead ? 6.0 : 3.0) * power));
            if (undead) e.igniteForSeconds(3.0f);
        }
        ring(p, ParticleTypes.END_ROD, radius, 0.25);
        ring(p, ParticleTypes.WAX_ON, radius * 0.55, 0.35);
        ring(p, ParticleTypes.FLAME, 2.5, 0.2);
        sound(p, SoundEvents.BEACON_POWER_SELECT, 1.2f);
        sound(p, SoundEvents.MACE_SMASH_GROUND, 0.9f);
        return true;
    }

    // Berserker: pay 2 hearts for a burst of strength, speed and haste.
    private static boolean bloodrage(ServerPlayer p, ItemStack weapon, double power) {
        if (p.getHealth() <= 5.0f) {
            p.displayClientMessage(Component.translatable("message.sevnworld_heroes.ability.too_weak")
                    .withStyle(ChatFormatting.RED), true);
            return false;
        }
        p.setHealth(p.getHealth() - 4.0f);
        int duration = ticks(160, power);
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, duration, 0));
        p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, duration, 0));
        p.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED, duration, 0));
        ring(p, ParticleTypes.FLAME, 2.4, 0.35);
        ring(p, ParticleTypes.DAMAGE_INDICATOR, 2.8, 0.9);
        p.serverLevel().sendParticles(ParticleTypes.ANGRY_VILLAGER, p.getX(), p.getY() + 1.8, p.getZ(), 8, 0.5, 0.3, 0.5, 0);
        sound(p, SoundEvents.RAVAGER_ROAR, 1.2f);
        return true;
    }

    // Druid: roots hold monsters in place; allies get Regeneration (which the Druid passive boosts).
    private static boolean entangle(ServerPlayer p, ItemStack weapon, double power) {
        double radius = 7.0;
        int duration = ticks(80, power);
        for (LivingEntity e : enemies(p, radius)) {
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, duration, 3), p);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, duration, 0), p);
            p.serverLevel().sendParticles(ParticleTypes.HAPPY_VILLAGER, e.getX(), e.getY() + 0.3, e.getZ(), 10, 0.4, 0.3, 0.4, 0);
        }
        for (Player ally : allies(p, radius)) {
            ally.addEffect(new MobEffectInstance(MobEffects.REGENERATION, ticks(100, power), 1));
        }
        ring(p, ParticleTypes.SPORE_BLOSSOM_AIR, radius, 0.4);
        ring(p, ParticleTypes.CHERRY_LEAVES, radius * 0.65, 1.2);
        ring(p, ParticleTypes.HAPPY_VILLAGER, 2.8, 0.3);
        sound(p, SoundEvents.MOSS_PLACE, 0.8f);
        return true;
    }

    // --- helpers ---------------------------------------------------------------------------

    private static int ticks(int base, double power) {
        return Math.max(1, (int) Math.round(base * power));
    }

    private static List<LivingEntity> enemies(ServerPlayer p, double radius) {
        return p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(radius),
                e -> e instanceof Enemy && e.isAlive() && e.distanceToSqr(p) <= radius * radius);
    }

    private static List<Player> allies(ServerPlayer p, double radius) {
        return p.level().getEntitiesOfClass(Player.class, p.getBoundingBox().inflate(radius),
                e -> e.isAlive() && !e.isSpectator() && e.distanceToSqr(p) <= radius * radius);
    }

    private static void ring(ServerPlayer p, ParticleOptions particle, double radius, double yOffset) {
        ServerLevel level = p.serverLevel();
        for (int i = 0; i < 36; i++) {
            double a = Math.PI * 2 * i / 36;
            level.sendParticles(particle, p.getX() + Math.cos(a) * radius, p.getY() + yOffset, p.getZ() + Math.sin(a) * radius,
                    1, 0.04, 0.1, 0.04, 0.01);
        }
    }

    private static void sound(ServerPlayer p, SoundEvent sound, float pitch) {
        p.level().playSound(null, p.blockPosition(), sound, SoundSource.PLAYERS, 1.0f, pitch);
    }

    private HeroAbilities() {}
}
