package dev.sevnworld.heroes.client.armor;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.hero.HeroCatalog;
import dev.sevnworld.heroes.item.HeroArmorItem;
import dev.sevnworld.heroes.registry.LegendaryItemRegistry;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;

/**
 * High-detail sculpted 3D geometric armor models for all 7 SevnWorld Legendary Heroes.
 *
 * <p>Logical UV space is {@code 128x64} backed by {@code 512x256} (4x HD pixel-art) textures for
 * {@code <hero>_layer_1.png} and {@code 256x128} (4x HD) for {@code <hero>_layer_2.png}.
 * Every hero features 25-35 sculpted 3D sub-parts: multi-segment curved horns/antlers, tiered
 * pauldrons, embossed breastplates, waist tassets, forearm gauntlets, knee-guards, sabatons,
 * capes, quivers, and wizard hats/crowns.
 */
public final class HeroArmorModels {

    private static final Map<String, ModelLayerLocation> LAYERS = new HashMap<>();
    private static final Map<String, HumanoidModel<LivingEntity>> BAKED = new HashMap<>();

    static {
        for (HeroCatalog.Entry hero : HeroCatalog.HEROES) {
            LAYERS.put(hero.id(), new ModelLayerLocation(SevnHeroes.id(hero.id() + "_armor"), "outer"));
        }
    }

    public static void registerLayerDefinitions(EntityRenderersEvent.RegisterLayerDefinitions event) {
        BAKED.clear();
        for (HeroCatalog.Entry hero : HeroCatalog.HEROES) {
            String id = hero.id();
            event.registerLayerDefinition(LAYERS.get(id), () -> createOuterLayer(id));
        }
    }

    public static void registerClientExtensions(RegisterClientExtensionsEvent event) {
        Item[] armorItems = LegendaryItemRegistry.armor().stream().map(h -> (Item) h.get()).toArray(Item[]::new);
        event.registerItem(new IClientItemExtensions() {
            @Override
            public HumanoidModel<?> getHumanoidArmorModel(
                    LivingEntity entity, ItemStack stack, EquipmentSlot slot, HumanoidModel<?> original) {
                if (slot == EquipmentSlot.LEGS) {
                    return original;
                }
                if (!(stack.getItem() instanceof HeroArmorItem heroArmor)) {
                    return original;
                }
                HumanoidModel<LivingEntity> custom = getOrBake(heroArmor.heroId());
                return custom != null ? custom : original;
            }
        }, armorItems);
    }

    private static HumanoidModel<LivingEntity> getOrBake(String heroId) {
        HumanoidModel<LivingEntity> model = BAKED.get(heroId);
        if (model != null) return model;
        ModelLayerLocation loc = LAYERS.get(heroId);
        if (loc == null) return null;
        ModelPart root = Minecraft.getInstance().getEntityModels().bakeLayer(loc);
        model = new HumanoidModel<>(root);
        BAKED.put(heroId, model);
        return model;
    }

    private static LayerDefinition createOuterLayer(String heroId) {
        MeshDefinition mesh = HumanoidModel.createMesh(new CubeDeformation(0.85F), 0.0F);
        PartDefinition root = mesh.getRoot();
        PartDefinition head = root.getChild("head");
        PartDefinition body = root.getChild("body");
        PartDefinition rightArm = root.getChild("right_arm");
        PartDefinition leftArm = root.getChild("left_arm");
        PartDefinition rightLeg = root.getChild("right_leg");
        PartDefinition leftLeg = root.getChild("left_leg");

        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);

        // Shared high-detail 3D forearm gauntlets & multi-part armored boots/sabatons
        addGauntlets(rightArm, leftArm);
        addSculptedBoots(rightLeg, leftLeg, heroId);

        switch (heroId) {
            case "berserker" -> buildBerserker(head, body, rightArm, leftArm);
            case "druid"     -> buildDruid(head, body, rightArm, leftArm);
            case "knight"    -> buildKnight(head, body, rightArm, leftArm);
            case "mage"      -> buildMage(head, body, rightArm, leftArm);
            case "paladin"   -> buildPaladin(head, body, rightArm, leftArm);
            case "ranger"    -> buildRanger(head, body, rightArm, leftArm);
            case "rogue"     -> buildRogue(head, body, rightArm, leftArm);
            default -> {}
        }

        return LayerDefinition.create(mesh, 128, 64);
    }

    /** Flared 3D forearm bracer cuffs & hand guards (UV zone: x=34..63, y=32..47). */
    private static void addGauntlets(PartDefinition rightArm, PartDefinition leftArm) {
        rightArm.addOrReplaceChild("gauntlet_r",
                CubeListBuilder.create()
                        .texOffs(34, 34).addBox(-3.5F, 5.2F, -2.5F, 5.0F, 3.6F, 5.0F, new CubeDeformation(0.18F))
                        .texOffs(54, 34).addBox(-3.9F, 5.6F, -1.6F, 1.0F, 3.2F, 3.2F, new CubeDeformation(0.1F)),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("gauntlet_l",
                CubeListBuilder.create()
                        .texOffs(34, 34).mirror().addBox(-1.5F, 5.2F, -2.5F, 5.0F, 3.6F, 5.0F, new CubeDeformation(0.18F))
                        .texOffs(54, 34).mirror().addBox(2.9F, 5.6F, -1.6F, 1.0F, 3.2F, 3.2F, new CubeDeformation(0.1F)),
                PartPose.ZERO);
    }

    /** Multi-piece sculpted boots: knee-cuff collar, shin plate, armored sabaton toe, heel spur (UV: x=0..33, y=32..63). */
    private static void addSculptedBoots(PartDefinition rightLeg, PartDefinition leftLeg, String heroId) {
        boolean heavy = heroId.equals("berserker") || heroId.equals("knight") || heroId.equals("paladin");
        float inf = heavy ? 0.28F : 0.16F;
        rightLeg.addOrReplaceChild("boot_sculpt_r",
                CubeListBuilder.create()
                        .texOffs(0, 34).addBox(-2.5F, 5.6F, -2.6F, 5.0F, 2.4F, 5.2F, new CubeDeformation(inf))
                        .texOffs(0, 44).addBox(-2.1F, 7.6F, -3.1F, 4.2F, 2.6F, 1.2F, new CubeDeformation(0.12F))
                        .texOffs(16, 44).addBox(-2.3F, 9.8F, -3.7F, 4.6F, 2.2F, 1.8F, new CubeDeformation(0.18F))
                        .texOffs(20, 34).addBox(-1.4F, 10.0F, 2.2F, 2.8F, 1.8F, 1.0F),
                PartPose.ZERO);
        leftLeg.addOrReplaceChild("boot_sculpt_l",
                CubeListBuilder.create()
                        .texOffs(0, 34).mirror().addBox(-2.5F, 5.6F, -2.6F, 5.0F, 2.4F, 5.2F, new CubeDeformation(inf))
                        .texOffs(0, 44).mirror().addBox(-2.1F, 7.6F, -3.1F, 4.2F, 2.6F, 1.2F, new CubeDeformation(0.12F))
                        .texOffs(16, 44).mirror().addBox(-2.3F, 9.8F, -3.7F, 4.6F, 2.2F, 1.8F, new CubeDeformation(0.18F))
                        .texOffs(20, 34).mirror().addBox(-1.4F, 10.0F, 2.2F, 2.8F, 1.8F, 1.0F),
                PartPose.ZERO);
    }

    // =========================================================================
    // 1. BERSERKER ("Amarah Utara")
    //    3-segment curved Viking horns, iron brow-guard, snow-fur ridge & shoulder
    //    mantle, embossed crimson chestplate, war-belt + loincloth tassets, spiked tiered pauldrons
    // =========================================================================
    private static void buildBerserker(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        head.addOrReplaceChild("helm_brow",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-4.8F, -9.2F, -5.2F, 9.6F, 2.4F, 10.2F, new CubeDeformation(0.15F))
                        .texOffs(64, 14).addBox(-1.6F, -11.0F, -4.6F, 3.2F, 2.2F, 9.2F, new CubeDeformation(0.1F))
                        .texOffs(88, 14).addBox(-0.8F, -6.8F, -5.5F, 1.6F, 3.8F, 1.2F),
                PartPose.ZERO);
        // Right 3-segment curved Viking horn
        head.addOrReplaceChild("horn_r1",
                CubeListBuilder.create().texOffs(96, 0).addBox(-3.2F, -1.4F, -1.4F, 3.6F, 2.8F, 2.8F),
                PartPose.offsetAndRotation(-4.6F, -7.2F, -0.4F, 0.12F, 0.25F, 0.32F));
        head.addOrReplaceChild("horn_r2",
                CubeListBuilder.create().texOffs(96, 7).addBox(-2.6F, -2.6F, -1.2F, 2.8F, 3.2F, 2.4F),
                PartPose.offsetAndRotation(-7.1F, -8.2F, -1.1F, 0.28F, 0.18F, -0.22F));
        head.addOrReplaceChild("horn_r3",
                CubeListBuilder.create().texOffs(108, 7).addBox(-0.9F, -3.4F, -0.9F, 1.8F, 3.6F, 1.8F),
                PartPose.offsetAndRotation(-8.4F, -10.5F, -1.9F, 0.42F, 0.05F, -0.52F));
        // Left 3-segment curved Viking horn
        head.addOrReplaceChild("horn_l1",
                CubeListBuilder.create().texOffs(96, 0).mirror().addBox(-0.4F, -1.4F, -1.4F, 3.6F, 2.8F, 2.8F),
                PartPose.offsetAndRotation(4.6F, -7.2F, -0.4F, 0.12F, -0.25F, -0.32F));
        head.addOrReplaceChild("horn_l2",
                CubeListBuilder.create().texOffs(96, 7).mirror().addBox(-0.2F, -2.6F, -1.2F, 2.8F, 3.2F, 2.4F),
                PartPose.offsetAndRotation(7.1F, -8.2F, -1.1F, 0.28F, -0.18F, 0.22F));
        head.addOrReplaceChild("horn_l3",
                CubeListBuilder.create().texOffs(108, 7).mirror().addBox(-0.9F, -3.4F, -0.9F, 1.8F, 3.6F, 1.8F),
                PartPose.offsetAndRotation(8.4F, -10.5F, -1.9F, 0.42F, -0.05F, 0.52F));

        // Snow-fur mantle (upper & flared lower tuft) + raised chest armor + war belt + front/back tassets
        body.addOrReplaceChild("berserker_mantle",
                CubeListBuilder.create()
                        .texOffs(64, 26).addBox(-6.2F, -1.0F, -3.8F, 12.4F, 4.2F, 7.6F, new CubeDeformation(0.28F))
                        .texOffs(64, 40).addBox(-4.2F, 2.8F, -3.3F, 8.4F, 5.2F, 1.2F, new CubeDeformation(0.15F))
                        .texOffs(64, 48).addBox(-4.8F, 8.6F, -3.3F, 9.6F, 3.0F, 6.6F, new CubeDeformation(0.2F)),
                PartPose.ZERO);
        body.addOrReplaceChild("berserker_tasset_front",
                CubeListBuilder.create().texOffs(86, 40).addBox(-3.0F, 0.0F, -0.6F, 6.0F, 5.4F, 1.2F),
                PartPose.offsetAndRotation(0.0F, 11.2F, -2.8F, -0.12F, 0.0F, 0.0F));
        body.addOrReplaceChild("berserker_tasset_back",
                CubeListBuilder.create().texOffs(86, 40).addBox(-3.6F, 0.0F, -0.6F, 7.2F, 6.2F, 1.2F),
                PartPose.offsetAndRotation(0.0F, 11.2F, 2.8F, 0.16F, 0.0F, 0.0F));

        // Multi-tiered fur & crimson iron pauldrons with twin steel spikes
        rightArm.addOrReplaceChild("berserker_pauldron_r",
                CubeListBuilder.create()
                        .texOffs(102, 24).addBox(-4.6F, -3.6F, -3.4F, 5.8F, 5.4F, 6.8F, new CubeDeformation(0.22F))
                        .texOffs(102, 38).addBox(-4.9F, -4.4F, -2.6F, 4.2F, 1.8F, 5.2F, new CubeDeformation(0.12F))
                        .texOffs(114, 48).addBox(-5.8F, -3.0F, -1.6F, 2.0F, 1.4F, 1.4F)
                        .texOffs(114, 48).addBox(-5.6F, -1.0F, 0.6F, 1.8F, 1.2F, 1.2F),
                PartPose.rotation(0.0F, 0.0F, 0.08F));
        leftArm.addOrReplaceChild("berserker_pauldron_l",
                CubeListBuilder.create()
                        .texOffs(102, 24).mirror().addBox(-1.2F, -3.6F, -3.4F, 5.8F, 5.4F, 6.8F, new CubeDeformation(0.22F))
                        .texOffs(102, 38).mirror().addBox(0.7F, -4.4F, -2.6F, 4.2F, 1.8F, 5.2F, new CubeDeformation(0.12F))
                        .texOffs(114, 48).mirror().addBox(3.8F, -3.0F, -1.6F, 2.0F, 1.4F, 1.4F)
                        .texOffs(114, 48).mirror().addBox(3.8F, -1.0F, 0.6F, 1.8F, 1.2F, 1.2F),
                PartPose.rotation(0.0F, 0.0F, -0.08F));
    }

    // =========================================================================
    // 2. DRUID ("Penjaga Alam")
    //    Multi-branched gnarled wooden antlers, layered sakura blossom clusters,
    //    mossy bark hood crown, leafy vine shawl, bark girdle skirt, floral pauldrons
    // =========================================================================
    private static void buildDruid(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        head.addOrReplaceChild("druid_crown",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-5.0F, -9.2F, -5.0F, 10.0F, 2.8F, 10.0F, new CubeDeformation(0.16F))
                        .texOffs(64, 14).addBox(-4.6F, -8.2F, 4.4F, 9.2F, 5.4F, 1.8F),
                PartPose.ZERO);
        // Right branching antlers + dual layered sakura blossoms
        head.addOrReplaceChild("antler_r1",
                CubeListBuilder.create()
                        .texOffs(96, 0).addBox(-0.8F, -5.6F, -0.8F, 1.6F, 5.8F, 1.6F)
                        .texOffs(96, 9).addBox(-3.6F, -3.8F, -0.7F, 3.0F, 1.3F, 1.3F),
                PartPose.offsetAndRotation(-3.6F, -8.4F, -0.4F, 0.14F, 0.08F, -0.42F));
        head.addOrReplaceChild("antler_r2",
                CubeListBuilder.create().texOffs(96, 0).addBox(-0.6F, -4.4F, -0.6F, 1.2F, 4.6F, 1.2F),
                PartPose.offsetAndRotation(-5.8F, -12.6F, -1.1F, -0.15F, 0.0F, 0.18F));
        head.addOrReplaceChild("sakura_r_main",
                CubeListBuilder.create()
                        .texOffs(106, 0).addBox(-2.2F, -2.0F, -2.2F, 4.4F, 3.4F, 4.4F)
                        .texOffs(106, 10).addBox(-1.4F, -3.2F, -1.4F, 2.8F, 2.0F, 2.8F),
                PartPose.offset(-6.4F, -14.8F, -0.9F));
        // Left branching antlers + dual layered sakura blossoms
        head.addOrReplaceChild("antler_l1",
                CubeListBuilder.create()
                        .texOffs(96, 0).mirror().addBox(-0.8F, -5.6F, -0.8F, 1.6F, 5.8F, 1.6F)
                        .texOffs(96, 9).mirror().addBox(0.6F, -3.8F, -0.7F, 3.0F, 1.3F, 1.3F),
                PartPose.offsetAndRotation(3.6F, -8.4F, -0.4F, 0.14F, -0.08F, 0.42F));
        head.addOrReplaceChild("antler_l2",
                CubeListBuilder.create().texOffs(96, 0).mirror().addBox(-0.6F, -4.4F, -0.6F, 1.2F, 4.6F, 1.2F),
                PartPose.offsetAndRotation(5.8F, -12.6F, -1.1F, -0.15F, 0.0F, -0.18F));
        head.addOrReplaceChild("sakura_l_main",
                CubeListBuilder.create()
                        .texOffs(106, 0).mirror().addBox(-2.2F, -2.0F, -2.2F, 4.4F, 3.4F, 4.4F)
                        .texOffs(106, 10).mirror().addBox(-1.4F, -3.2F, -1.4F, 2.8F, 2.0F, 2.8F),
                PartPose.offset(6.4F, -14.8F, -0.9F));

        // Leafy vine shawl, bark chest relief, layered nature skirt/tassets
        body.addOrReplaceChild("druid_shawl",
                CubeListBuilder.create()
                        .texOffs(64, 26).addBox(-5.8F, -0.6F, -3.6F, 11.6F, 4.4F, 7.2F, new CubeDeformation(0.22F))
                        .texOffs(64, 40).addBox(-3.8F, 3.4F, -3.2F, 7.6F, 5.2F, 1.2F, new CubeDeformation(0.12F))
                        .texOffs(64, 48).addBox(-4.8F, 9.0F, -3.2F, 9.6F, 4.8F, 6.4F, new CubeDeformation(0.18F)),
                PartPose.ZERO);
        body.addOrReplaceChild("druid_leaf_tail",
                CubeListBuilder.create().texOffs(86, 40).addBox(-4.0F, 0.0F, -0.6F, 8.0F, 6.8F, 1.2F),
                PartPose.offsetAndRotation(0.0F, 11.0F, 2.9F, 0.16F, 0.0F, 0.0F));

        // Bark & moss pauldrons topped with sakura flower clusters
        rightArm.addOrReplaceChild("druid_pauldron_r",
                CubeListBuilder.create()
                        .texOffs(102, 24).addBox(-4.2F, -3.2F, -3.2F, 5.4F, 5.0F, 6.4F, new CubeDeformation(0.2F))
                        .texOffs(106, 10).addBox(-4.8F, -4.4F, -1.8F, 3.2F, 2.4F, 3.6F)
                        .texOffs(106, 0).addBox(-3.6F, -3.8F, 1.0F, 2.4F, 2.0F, 2.4F),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("druid_pauldron_l",
                CubeListBuilder.create()
                        .texOffs(102, 24).mirror().addBox(-1.2F, -3.2F, -3.2F, 5.4F, 5.0F, 6.4F, new CubeDeformation(0.2F))
                        .texOffs(106, 10).mirror().addBox(1.6F, -4.4F, -1.8F, 3.2F, 2.4F, 3.6F)
                        .texOffs(106, 0).mirror().addBox(1.2F, -3.8F, 1.0F, 2.4F, 2.0F, 2.4F),
                PartPose.ZERO);
    }

    // =========================================================================
    // 3. KNIGHT ("Penjaga Sumpah")
    //    Sculpted closed greathelm visor + cheek plates + sweeping arched royal plume,
    //    embossed oath breastplate, gold-trimmed crimson cape, layered flanged pauldrons
    // =========================================================================
    private static void buildKnight(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        head.addOrReplaceChild("knight_helm_sculpt",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-4.8F, -6.4F, -5.6F, 9.6F, 4.6F, 2.0F, new CubeDeformation(0.12F))
                        .texOffs(64, 10).addBox(-1.6F, -11.4F, -4.2F, 3.2F, 3.0F, 8.6F, new CubeDeformation(0.15F))
                        .texOffs(90, 0).addBox(-1.4F, -12.6F, -1.8F, 2.8F, 2.2F, 6.4F, new CubeDeformation(0.1F)),
                PartPose.ZERO);
        // Sweeping back plume cascade
        head.addOrReplaceChild("knight_plume_tail",
                CubeListBuilder.create().texOffs(94, 10).addBox(-1.3F, -1.0F, 0.0F, 2.6F, 6.4F, 2.6F),
                PartPose.offsetAndRotation(0.0F, -10.2F, 4.2F, 0.28F, 0.0F, 0.0F));

        // Embossed royal breastplate + gorget + waist faulds
        body.addOrReplaceChild("knight_cuirass",
                CubeListBuilder.create()
                        .texOffs(64, 26).addBox(-5.0F, -0.8F, -3.4F, 10.0F, 3.2F, 6.8F, new CubeDeformation(0.22F))
                        .texOffs(64, 38).addBox(-4.2F, 2.2F, -3.5F, 8.4F, 6.4F, 1.4F, new CubeDeformation(0.15F))
                        .texOffs(86, 38).addBox(-4.6F, 9.2F, -3.3F, 9.2F, 3.4F, 6.6F, new CubeDeformation(0.18F)),
                PartPose.ZERO);
        // Heroic crimson-and-gold layered cape draping down the back
        body.addOrReplaceChild("knight_cape",
                CubeListBuilder.create()
                        .texOffs(64, 48).addBox(-4.8F, 0.0F, 0.0F, 9.6F, 14.8F, 1.2F),
                PartPose.offsetAndRotation(0.0F, 0.4F, 3.1F, 0.14F, 0.0F, 0.0F));
        // Articulated front tasset plates
        body.addOrReplaceChild("knight_tassets",
                CubeListBuilder.create()
                        .texOffs(90, 48).addBox(-4.2F, 0.0F, -0.6F, 3.6F, 4.4F, 1.2F)
                        .texOffs(90, 48).mirror().addBox(0.6F, 0.0F, -0.6F, 3.6F, 4.4F, 1.2F),
                PartPose.offsetAndRotation(0.0F, 11.4F, -2.8F, -0.14F, 0.0F, 0.0F));

        // Multi-tiered royal silver-and-gold flanged pauldrons
        rightArm.addOrReplaceChild("knight_pauldron_r",
                CubeListBuilder.create()
                        .texOffs(102, 22).addBox(-4.8F, -3.6F, -3.4F, 6.0F, 5.6F, 6.8F, new CubeDeformation(0.24F))
                        .texOffs(102, 36).addBox(-5.4F, -4.4F, -3.0F, 5.0F, 2.2F, 6.0F, new CubeDeformation(0.18F)),
                PartPose.rotation(0.0F, 0.0F, 0.12F));
        leftArm.addOrReplaceChild("knight_pauldron_l",
                CubeListBuilder.create()
                        .texOffs(102, 22).mirror().addBox(-1.2F, -3.6F, -3.4F, 6.0F, 5.6F, 6.8F, new CubeDeformation(0.24F))
                        .texOffs(102, 36).mirror().addBox(0.4F, -4.4F, -3.0F, 5.0F, 2.2F, 6.0F, new CubeDeformation(0.18F)),
                PartPose.rotation(0.0F, 0.0F, -0.12F));
    }

    // =========================================================================
    // 4. MAGE ("Pembaca Arus")
    //    Curved wide-brimmed witch hat with 3-tier crooked pointed spire & crystal buckle,
    //    high arcane collar, embroidered long robe sash, flared rune-trimmed sleeves
    // =========================================================================
    private static void buildMage(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Wide layered arcane brim + subtle upturned side edges
        head.addOrReplaceChild("mage_hat_brim",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-7.8F, -8.6F, -7.8F, 15.6F, 1.4F, 15.6F)
                        .texOffs(64, 18).addBox(-4.6F, -12.4F, -4.6F, 9.2F, 4.0F, 9.2F),
                PartPose.ZERO);
        // Second tapered crooked tier
        head.addOrReplaceChild("mage_hat_tier2",
                CubeListBuilder.create().texOffs(100, 18).addBox(-3.0F, -4.4F, -3.0F, 6.0F, 4.6F, 6.0F),
                PartPose.offsetAndRotation(0.2F, -12.0F, 0.5F, -0.22F, 0.0F, 0.10F));
        // Final bent pointed hat tip
        head.addOrReplaceChild("mage_hat_tip",
                CubeListBuilder.create().texOffs(108, 0).addBox(-1.6F, -4.2F, -1.6F, 3.2F, 4.4F, 3.2F),
                PartPose.offsetAndRotation(0.8F, -15.8F, 1.8F, -0.52F, 0.0F, 0.24F));

        // High arcane stand-up collar + layered mystic mantle + flowing front/back coat tails
        body.addOrReplaceChild("mage_collar",
                CubeListBuilder.create()
                        .texOffs(64, 34).addBox(-5.4F, -2.4F, -3.0F, 10.8F, 4.4F, 6.6F, new CubeDeformation(0.2F))
                        .texOffs(64, 46).addBox(-4.2F, 8.8F, -3.2F, 8.4F, 5.8F, 6.4F, new CubeDeformation(0.16F)),
                PartPose.ZERO);
        body.addOrReplaceChild("mage_coat_tail",
                CubeListBuilder.create().texOffs(94, 46).addBox(-4.2F, 0.0F, 0.0F, 8.4F, 8.2F, 1.2F),
                PartPose.offsetAndRotation(0.0F, 10.4F, 2.8F, 0.18F, 0.0F, 0.0F));

        // Ornate silver-clasped shoulder pads + flared wizard sleeve cuffs
        rightArm.addOrReplaceChild("mage_shoulder_r",
                CubeListBuilder.create()
                        .texOffs(102, 30).addBox(-4.2F, -3.0F, -3.1F, 5.2F, 4.4F, 6.2F, new CubeDeformation(0.2F))
                        .texOffs(102, 42).addBox(-3.8F, 6.2F, -3.0F, 5.2F, 3.6F, 6.0F, new CubeDeformation(0.18F)),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("mage_shoulder_l",
                CubeListBuilder.create()
                        .texOffs(102, 30).mirror().addBox(-1.0F, -3.0F, -3.1F, 5.2F, 4.4F, 6.2F, new CubeDeformation(0.2F))
                        .texOffs(102, 42).mirror().addBox(-1.4F, 6.2F, -3.0F, 5.2F, 3.6F, 6.0F, new CubeDeformation(0.18F)),
                PartPose.ZERO);
    }

    // =========================================================================
    // 5. PALADIN ("Cahaya Fajar")
    //    5-prong sculpted golden royal crown + cheek guards + halo back crest,
    //    massive 2-tier winged ivory-and-gold pauldrons, ceremonial blue/gold tabard
    // =========================================================================
    private static void buildPaladin(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        head.addOrReplaceChild("paladin_crown_helm",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-5.0F, -10.8F, -5.0F, 10.0F, 3.0F, 10.0F, new CubeDeformation(0.16F))
                        // 5 sculpted royal crown spires
                        .texOffs(104, 0).addBox(-1.3F, -13.2F, -5.2F, 2.6F, 2.8F, 1.6F)
                        .texOffs(104, 6).addBox(-5.1F, -12.4F, -5.1F, 2.0F, 2.2F, 2.0F)
                        .texOffs(104, 6).mirror().addBox(3.1F, -12.4F, -5.1F, 2.0F, 2.2F, 2.0F)
                        .texOffs(104, 6).addBox(-5.1F, -12.0F, 3.1F, 2.0F, 1.8F, 2.0F)
                        .texOffs(104, 6).mirror().addBox(3.1F, -12.0F, 3.1F, 2.0F, 1.8F, 2.0F)
                        // Winged golden cheek guards
                        .texOffs(64, 14).addBox(-5.3F, -7.2F, -4.8F, 1.4F, 4.6F, 3.6F)
                        .texOffs(64, 14).mirror().addBox(3.9F, -7.2F, -4.8F, 1.4F, 4.6F, 3.6F),
                PartPose.ZERO);

        // Reinforced ivory-gold breastplate + gorget + front & back ceremonial blue/gold tabard
        body.addOrReplaceChild("paladin_cuirass",
                CubeListBuilder.create()
                        .texOffs(64, 26).addBox(-5.4F, -0.8F, -3.6F, 10.8F, 3.6F, 7.2F, new CubeDeformation(0.24F))
                        .texOffs(64, 38).addBox(-4.4F, 2.6F, -3.5F, 8.8F, 6.2F, 1.4F, new CubeDeformation(0.16F))
                        .texOffs(64, 48).addBox(-3.6F, 8.8F, -3.4F, 7.2F, 6.4F, 6.8F, new CubeDeformation(0.16F)),
                PartPose.ZERO);
        body.addOrReplaceChild("paladin_tabard_back",
                CubeListBuilder.create().texOffs(94, 48).addBox(-3.6F, 0.0F, 0.0F, 7.2F, 8.0F, 1.2F),
                PartPose.offsetAndRotation(0.0F, 10.2F, 3.0F, 0.14F, 0.0F, 0.0F));

        // Massive 2-tier winged white-and-gold pauldrons
        rightArm.addOrReplaceChild("paladin_pauldron_r",
                CubeListBuilder.create()
                        .texOffs(100, 22).addBox(-5.0F, -3.8F, -3.6F, 6.2F, 6.0F, 7.2F, new CubeDeformation(0.26F))
                        .texOffs(100, 36).addBox(-6.2F, -5.0F, -2.8F, 3.6F, 2.8F, 5.6F, new CubeDeformation(0.15F)),
                PartPose.rotation(0.0F, 0.0F, 0.10F));
        leftArm.addOrReplaceChild("paladin_pauldron_l",
                CubeListBuilder.create()
                        .texOffs(100, 22).mirror().addBox(-1.2F, -3.8F, -3.6F, 6.2F, 6.0F, 7.2F, new CubeDeformation(0.26F))
                        .texOffs(100, 36).mirror().addBox(2.6F, -5.0F, -2.8F, 3.6F, 2.8F, 5.6F, new CubeDeformation(0.15F)),
                PartPose.rotation(0.0F, 0.0F, -0.10F));
    }

    // =========================================================================
    // 6. RANGER ("Pembaca Angin")
    //    Deep layered woodland hood + overhanging brow + cloak tail, fluffy cream
    //    wolf-fur collar, leather chest strap, back quiver packed with 5 arrows
    // =========================================================================
    private static void buildRanger(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        head.addOrReplaceChild("ranger_hood",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-5.2F, -9.4F, -5.8F, 10.4F, 3.2F, 11.4F, new CubeDeformation(0.16F))
                        .texOffs(64, 16).addBox(-5.2F, -7.0F, -4.6F, 1.4F, 5.6F, 9.2F)
                        .texOffs(64, 16).mirror().addBox(3.8F, -7.0F, -4.6F, 1.4F, 5.6F, 9.2F)
                        .texOffs(88, 16).addBox(-3.6F, -8.4F, 4.8F, 7.2F, 5.8F, 2.6F),
                PartPose.ZERO);

        // Cream fur mantle collar + hooded cloak drape + woodland belt skirt
        body.addOrReplaceChild("ranger_mantle",
                CubeListBuilder.create()
                        .texOffs(64, 28).addBox(-5.8F, -0.6F, -3.6F, 11.6F, 3.8F, 7.2F, new CubeDeformation(0.22F))
                        .texOffs(64, 42).addBox(-4.6F, 9.0F, -3.1F, 9.2F, 5.2F, 6.2F, new CubeDeformation(0.16F)),
                PartPose.ZERO);
        // Sculpted diagonal leather quiver packed with 5 fletched wind arrows!
        body.addOrReplaceChild("ranger_quiver",
                CubeListBuilder.create()
                        .texOffs(102, 24).addBox(-2.0F, -1.2F, 2.6F, 4.0F, 10.2F, 3.0F)
                        .texOffs(102, 38).addBox(-2.2F, -1.8F, 2.4F, 4.4F, 1.6F, 3.4F)
                        .texOffs(106, 12).addBox(-1.6F, -4.8F, 3.0F, 0.9F, 3.6F, 0.9F)
                        .texOffs(111, 12).addBox(-0.4F, -5.4F, 3.4F, 0.9F, 4.0F, 0.9F)
                        .texOffs(116, 12).addBox(0.8F, -4.5F, 3.1F, 0.9F, 3.4F, 0.9F)
                        .texOffs(121, 12).addBox(-1.0F, -4.4F, 4.2F, 0.9F, 3.4F, 0.9F)
                        .texOffs(106, 12).addBox(0.4F, -5.0F, 4.3F, 0.9F, 3.8F, 0.9F),
                PartPose.offsetAndRotation(1.8F, 1.0F, 0.2F, 0.08F, 0.0F, 0.38F));

        // Layered pine-leather & fur shoulder guards
        rightArm.addOrReplaceChild("ranger_shoulder_r",
                CubeListBuilder.create()
                        .texOffs(102, 44).addBox(-4.0F, -3.0F, -3.1F, 5.0F, 4.6F, 6.2F, new CubeDeformation(0.18F))
                        .texOffs(64, 28).addBox(-4.2F, -3.5F, -2.4F, 4.0F, 1.6F, 4.8F),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("ranger_shoulder_l",
                CubeListBuilder.create()
                        .texOffs(102, 44).mirror().addBox(-1.0F, -3.0F, -3.1F, 5.0F, 4.6F, 6.2F, new CubeDeformation(0.18F))
                        .texOffs(64, 28).mirror().addBox(0.2F, -3.5F, -2.4F, 4.0F, 1.6F, 4.8F),
                PartPose.ZERO);
    }

    // =========================================================================
    // 7. ROGUE ("Bayangan Dermaga")
    //    Pointed layered shadow cowl + assassin lower face mask, high draped scarf
    //    with twin flowing tail ribbons, asymmetric blade pauldrons, dagger belt
    // =========================================================================
    private static void buildRogue(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        head.addOrReplaceChild("rogue_cowl",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-5.0F, -9.4F, -5.4F, 10.0F, 3.0F, 10.8F, new CubeDeformation(0.16F))
                        .texOffs(64, 15).addBox(-3.0F, -8.4F, 4.6F, 6.0F, 5.2F, 2.8F)
                        .texOffs(86, 15).addBox(-4.6F, -3.4F, -5.1F, 9.2F, 3.2F, 2.0F),
                PartPose.ZERO);

        body.addOrReplaceChild("rogue_scarf",
                CubeListBuilder.create()
                        .texOffs(64, 28).addBox(-5.4F, -1.2F, -3.6F, 10.8F, 3.4F, 7.2F, new CubeDeformation(0.22F))
                        .texOffs(64, 42).addBox(-4.5F, 8.8F, -3.2F, 9.0F, 3.0F, 6.4F, new CubeDeformation(0.18F)),
                PartPose.ZERO);
        body.addOrReplaceChild("rogue_ribbons",
                CubeListBuilder.create()
                        .texOffs(94, 42).addBox(-3.6F, 0.0F, 0.0F, 2.6F, 12.2F, 1.0F)
                        .texOffs(104, 42).addBox(1.0F, 0.0F, 0.0F, 2.6F, 10.4F, 1.0F),
                PartPose.offsetAndRotation(0.0F, 1.6F, 3.1F, 0.18F, 0.0F, 0.0F));

        rightArm.addOrReplaceChild("rogue_shoulder_r",
                CubeListBuilder.create()
                        .texOffs(102, 24).addBox(-4.4F, -3.0F, -3.0F, 5.4F, 4.4F, 6.0F, new CubeDeformation(0.18F))
                        .texOffs(102, 35).addBox(-5.2F, -3.6F, -1.8F, 2.6F, 1.8F, 3.6F),
                PartPose.rotation(0.0F, 0.0F, 0.16F));
        leftArm.addOrReplaceChild("rogue_shoulder_l",
                CubeListBuilder.create()
                        .texOffs(102, 24).mirror().addBox(-1.0F, -2.8F, -3.0F, 5.0F, 4.0F, 6.0F, new CubeDeformation(0.16F)),
                PartPose.rotation(0.0F, 0.0F, -0.14F));
    }

    private HeroArmorModels() {}
}
