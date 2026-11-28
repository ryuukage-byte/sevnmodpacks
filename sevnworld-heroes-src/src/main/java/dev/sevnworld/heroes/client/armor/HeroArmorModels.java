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
 * Custom 3D geometric armor models for all 7 SevnWorld Legendary Heroes.
 *
 * <p>Uses a 128x64 outer armor texture atlas ({@code <hero>_layer_1.png}):
 * <ul>
 *   <li>Left 64x32 (x=0..63, y=0..31): standard humanoid armor UV layout.</li>
 *   <li>Right 64x64 (x=64..127, y=0..63) & lower-left (x=0..63, y=32..63): sculpted 3D attachments
 *       (Viking horns & fur mantle, Druid antlers & sakura clusters, Knight plumed helm & cape,
 *       Mage wide-brimmed pointed wizard hat, Paladin royal crown & winged pauldrons, Ranger hood
 *       & quiver with arrows, Rogue assassin cowl & scarf).</li>
 * </ul>
 * Leggings ({@code EquipmentSlot.LEGS}) use the vanilla inner model with custom 64x32 {@code <hero>_layer_2.png}.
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

    /**
     * Builds the 128x64 LayerDefinition for a hero's outer armor (Helmet, Chestplate, Boots).
     * Standard humanoid armor base cubes live in (0..63, 0..31); 3D sculptural pieces use the
     * dedicated ornament UV regions in (64..127, 0..63) and (0..63, 32..63).
     */
    private static LayerDefinition createOuterLayer(String heroId) {
        MeshDefinition mesh = HumanoidModel.createMesh(new CubeDeformation(0.95F), 0.0F);
        PartDefinition root = mesh.getRoot();
        PartDefinition head = root.getChild("head");
        PartDefinition body = root.getChild("body");
        PartDefinition rightArm = root.getChild("right_arm");
        PartDefinition leftArm = root.getChild("left_arm");
        PartDefinition rightLeg = root.getChild("right_leg");
        PartDefinition leftLeg = root.getChild("left_leg");

        // Replace hat with an empty part so our sculpted 3D helmet attachments never z-fight with the vanilla hat shell.
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);

        // Shared sculpted boot cuffs & shin plates (UV zone: x=0..63, y=32..47)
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

    private static void addSculptedBoots(PartDefinition rightLeg, PartDefinition leftLeg, String heroId) {
        boolean heavy = heroId.equals("berserker") || heroId.equals("knight") || heroId.equals("paladin");
        float inflate = heavy ? 1.25F : 1.12F;
        // Boot knee-cuff / fur-trim ring around lower leg
        rightLeg.addOrReplaceChild("boot_cuff_r",
                CubeListBuilder.create().texOffs(0, 34).addBox(-2.2F, 6.2F, -2.4F, 4.4F, 2.2F, 4.8F, new CubeDeformation(inflate * 0.25F))
                        .texOffs(20, 34).addBox(-2.0F, 9.8F, -3.4F, 4.0F, 2.2F, 1.4F, new CubeDeformation(0.2F)),
                PartPose.ZERO);
        leftLeg.addOrReplaceChild("boot_cuff_l",
                CubeListBuilder.create().texOffs(0, 34).mirror().addBox(-2.2F, 6.2F, -2.4F, 4.4F, 2.2F, 4.8F, new CubeDeformation(inflate * 0.25F))
                        .texOffs(20, 34).mirror().addBox(-2.0F, 9.8F, -3.4F, 4.0F, 2.2F, 1.4F, new CubeDeformation(0.2F)),
                PartPose.ZERO);
    }

    // 1. BERSERKER ("Amarah Utara"): Curved Viking horns, white fur collar/mantle, spiked heavy pauldrons
    private static void buildBerserker(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Helm brow crest + fur tuft
        head.addOrReplaceChild("helm_crest",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-4.6F, -9.2F, -5.0F, 9.2F, 2.0F, 10.0F, new CubeDeformation(0.15F))
                        .texOffs(64, 14).addBox(-1.5F, -10.8F, -4.5F, 3.0F, 2.0F, 9.0F, new CubeDeformation(0.1F)),
                PartPose.ZERO);
        // Right curved Viking horn
        head.addOrReplaceChild("horn_r_base",
                CubeListBuilder.create().texOffs(96, 0).addBox(-3.5F, -1.5F, -1.5F, 4.0F, 3.0F, 3.0F),
                PartPose.offsetAndRotation(-4.6F, -7.2F, -0.5F, 0.15F, 0.25F, 0.45F));
        head.addOrReplaceChild("horn_r_tip",
                CubeListBuilder.create().texOffs(96, 8).addBox(-1.2F, -4.5F, -1.2F, 2.4F, 4.5F, 2.4F),
                PartPose.offsetAndRotation(-7.4F, -8.5F, -1.2F, 0.35F, 0.1F, -0.35F));
        // Left curved Viking horn
        head.addOrReplaceChild("horn_l_base",
                CubeListBuilder.create().texOffs(96, 0).mirror().addBox(-0.5F, -1.5F, -1.5F, 4.0F, 3.0F, 3.0F),
                PartPose.offsetAndRotation(4.6F, -7.2F, -0.5F, 0.15F, -0.25F, -0.45F));
        head.addOrReplaceChild("horn_l_tip",
                CubeListBuilder.create().texOffs(96, 8).mirror().addBox(-1.2F, -4.5F, -1.2F, 2.4F, 4.5F, 2.4F),
                PartPose.offsetAndRotation(7.4F, -8.5F, -1.2F, 0.35F, -0.1F, 0.35F));
        // White snow-fur mantle across upper shoulders & back + heavy war belt
        body.addOrReplaceChild("fur_mantle",
                CubeListBuilder.create()
                        .texOffs(64, 28).addBox(-6.0F, -0.6F, -3.6F, 12.0F, 4.0F, 7.2F, new CubeDeformation(0.25F))
                        .texOffs(64, 42).addBox(-4.6F, 9.0F, -3.2F, 9.2F, 3.4F, 6.4F, new CubeDeformation(0.2F)),
                PartPose.ZERO);
        // Heavy spiked pauldrons
        rightArm.addOrReplaceChild("pauldron_r",
                CubeListBuilder.create()
                        .texOffs(102, 26).addBox(-4.2F, -3.2F, -3.2F, 5.4F, 5.2F, 6.4F, new CubeDeformation(0.2F))
                        .texOffs(110, 40).addBox(-5.2F, -2.5F, -0.8F, 2.0F, 1.6F, 1.6F),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("pauldron_l",
                CubeListBuilder.create()
                        .texOffs(102, 26).mirror().addBox(-1.2F, -3.2F, -3.2F, 5.4F, 5.2F, 6.4F, new CubeDeformation(0.2F))
                        .texOffs(110, 40).mirror().addBox(3.2F, -2.5F, -0.8F, 2.0F, 1.6F, 1.6F),
                PartPose.ZERO);
    }

    // 2. DRUID ("Penjaga Alam"): Branching wooden antlers + pink sakura blossom clusters + mossy mantle
    private static void buildDruid(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Bark crown & leaf hood rim
        head.addOrReplaceChild("bark_crown",
                CubeListBuilder.create().texOffs(64, 0).addBox(-4.8F, -9.0F, -4.8F, 9.6F, 2.4F, 9.6F, new CubeDeformation(0.15F)),
                PartPose.ZERO);
        // Right antler + fork + sakura blossom cluster
        head.addOrReplaceChild("antler_r_main",
                CubeListBuilder.create()
                        .texOffs(96, 0).addBox(-0.8F, -6.5F, -0.8F, 1.6F, 6.5F, 1.6F)
                        .texOffs(96, 10).addBox(-3.6F, -4.5F, -0.7F, 3.0F, 1.4F, 1.4F),
                PartPose.offsetAndRotation(-3.6F, -8.4F, -0.5F, 0.15F, 0.0F, -0.45F));
        head.addOrReplaceChild("sakura_r",
                CubeListBuilder.create().texOffs(108, 0).addBox(-2.0F, -2.0F, -2.0F, 4.0F, 3.2F, 4.0F),
                PartPose.offset(-6.2F, -12.6F, -1.0F));
        // Left antler + fork + sakura blossom cluster
        head.addOrReplaceChild("antler_l_main",
                CubeListBuilder.create()
                        .texOffs(96, 0).mirror().addBox(-0.8F, -6.5F, -0.8F, 1.6F, 6.5F, 1.6F)
                        .texOffs(96, 10).mirror().addBox(0.6F, -4.5F, -0.7F, 3.0F, 1.4F, 1.4F),
                PartPose.offsetAndRotation(3.6F, -8.4F, -0.5F, 0.15F, 0.0F, 0.45F));
        head.addOrReplaceChild("sakura_l",
                CubeListBuilder.create().texOffs(108, 0).mirror().addBox(-2.0F, -2.0F, -2.0F, 4.0F, 3.2F, 4.0F),
                PartPose.offset(6.2F, -12.6F, -1.0F));
        // Leafy vine shawl & bark girdle
        body.addOrReplaceChild("leaf_shawl",
                CubeListBuilder.create()
                        .texOffs(64, 28).addBox(-5.6F, -0.4F, -3.4F, 11.2F, 4.2F, 6.8F, new CubeDeformation(0.2F))
                        .texOffs(64, 42).addBox(-4.6F, 8.8F, -3.0F, 9.2F, 4.4F, 6.0F, new CubeDeformation(0.15F)),
                PartPose.ZERO);
        // Mossy bark pauldrons with sakura buds
        rightArm.addOrReplaceChild("moss_pauldron_r",
                CubeListBuilder.create()
                        .texOffs(102, 26).addBox(-4.0F, -3.0F, -3.0F, 5.0F, 4.8F, 6.0F, new CubeDeformation(0.2F))
                        .texOffs(108, 12).addBox(-4.4F, -3.6F, -1.6F, 2.8F, 2.2F, 3.2F),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("moss_pauldron_l",
                CubeListBuilder.create()
                        .texOffs(102, 26).mirror().addBox(-1.0F, -3.0F, -3.0F, 5.0F, 4.8F, 6.0F, new CubeDeformation(0.2F))
                        .texOffs(108, 12).mirror().addBox(1.6F, -3.6F, -1.6F, 2.8F, 2.2F, 3.2F),
                PartPose.ZERO);
    }

    // 3. KNIGHT ("Penjaga Sumpah"): Visored greathelm with blue/gold plume, royal pauldrons, crimson back cape
    private static void buildKnight(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Greathelm visor & royal crest plume
        head.addOrReplaceChild("visor_and_plume",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-4.8F, -6.2F, -5.4F, 9.6F, 4.0F, 2.0F, new CubeDeformation(0.1F))
                        .texOffs(64, 10).addBox(-1.4F, -11.4F, -3.8F, 2.8F, 3.0F, 8.2F, new CubeDeformation(0.15F))
                        .texOffs(92, 0).addBox(-1.2F, -10.0F, 4.2F, 2.4F, 5.6F, 2.4F),
                PartPose.ZERO);
        // Chestplate royal collar + heroic crimson cape drape + waist tassets
        body.addOrReplaceChild("royal_cuirass_and_cape",
                CubeListBuilder.create()
                        .texOffs(64, 28).addBox(-4.8F, -0.5F, -3.3F, 9.6F, 3.0F, 6.6F, new CubeDeformation(0.2F))
                        .texOffs(64, 40).addBox(-4.4F, 0.5F, 3.2F, 8.8F, 14.5F, 1.2F),
                PartPose.rotation(0.12F, 0.0F, 0.0F));
        // Flared gold-trimmed steel pauldrons
        rightArm.addOrReplaceChild("knight_pauldron_r",
                CubeListBuilder.create().texOffs(102, 26).addBox(-4.4F, -3.4F, -3.2F, 5.6F, 5.4F, 6.4F, new CubeDeformation(0.25F)),
                PartPose.rotation(0.0F, 0.0F, 0.1F));
        leftArm.addOrReplaceChild("knight_pauldron_l",
                CubeListBuilder.create().texOffs(102, 26).mirror().addBox(-1.2F, -3.4F, -3.2F, 5.6F, 5.4F, 6.4F, new CubeDeformation(0.25F)),
                PartPose.rotation(0.0F, 0.0F, -0.1F));
    }

    // 4. MAGE ("Pembaca Arus"): Wide-brimmed pointed arcane wizard hat, high mystic collar, flared rune shoulders
    private static void buildMage(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Wide brim of the arcane wizard hat
        head.addOrReplaceChild("hat_brim",
                CubeListBuilder.create().texOffs(64, 0).addBox(-7.5F, -8.6F, -7.5F, 15.0F, 1.4F, 15.0F),
                PartPose.ZERO);
        // Tapered hat crown
        head.addOrReplaceChild("hat_mid",
                CubeListBuilder.create().texOffs(64, 18).addBox(-4.2F, -12.6F, -4.2F, 8.4F, 4.4F, 8.4F),
                PartPose.rotation(-0.08F, 0.0F, 0.04F));
        // Angled pointed hat tip
        head.addOrReplaceChild("hat_tip",
                CubeListBuilder.create().texOffs(100, 18).addBox(-2.2F, -5.4F, -2.2F, 4.4F, 5.6F, 4.4F),
                PartPose.offsetAndRotation(0.4F, -12.2F, 0.8F, -0.35F, 0.0F, 0.16F));
        // High arcane mantle collar & flowing front/back robe sash
        body.addOrReplaceChild("arcane_mantle",
                CubeListBuilder.create()
                        .texOffs(64, 34).addBox(-5.2F, -1.6F, -3.2F, 10.4F, 3.6F, 6.6F, new CubeDeformation(0.2F))
                        .texOffs(64, 46).addBox(-3.6F, 9.2F, -3.1F, 7.2F, 5.4F, 6.2F, new CubeDeformation(0.15F)),
                PartPose.ZERO);
        // Layered violet-silver shoulder pads + flared cuffs
        rightArm.addOrReplaceChild("mage_shoulder_r",
                CubeListBuilder.create()
                        .texOffs(102, 32).addBox(-3.8F, -2.8F, -2.9F, 4.8F, 4.2F, 5.8F, new CubeDeformation(0.2F))
                        .texOffs(102, 44).addBox(-3.6F, 6.6F, -2.8F, 4.8F, 3.2F, 5.6F, new CubeDeformation(0.15F)),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("mage_shoulder_l",
                CubeListBuilder.create()
                        .texOffs(102, 32).mirror().addBox(-1.0F, -2.8F, -2.9F, 4.8F, 4.2F, 5.8F, new CubeDeformation(0.2F))
                        .texOffs(102, 44).mirror().addBox(-1.2F, 6.6F, -2.8F, 4.8F, 3.2F, 5.6F, new CubeDeformation(0.15F)),
                PartPose.ZERO);
    }

    // 5. PALADIN ("Cahaya Fajar"): Royal golden crown/halo helm, massive winged pauldrons, ceremonial blue/gold tabard
    private static void buildPaladin(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Golden royal crown prongs + radiant back crest
        head.addOrReplaceChild("paladin_crown",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-4.8F, -10.8F, -4.8F, 9.6F, 2.8F, 9.6F, new CubeDeformation(0.15F))
                        .texOffs(104, 0).addBox(-1.2F, -12.6F, -5.0F, 2.4F, 2.4F, 1.4F)
                        .texOffs(104, 6).addBox(-5.0F, -12.0F, -5.0F, 1.8F, 1.8F, 1.8F)
                        .texOffs(104, 6).mirror().addBox(3.2F, -12.0F, -5.0F, 1.8F, 1.8F, 1.8F),
                PartPose.ZERO);
        // Ceremonial gold-and-blue tabard + reinforced gorget
        body.addOrReplaceChild("paladin_tabard",
                CubeListBuilder.create()
                        .texOffs(64, 28).addBox(-5.2F, -0.6F, -3.5F, 10.4F, 3.4F, 7.0F, new CubeDeformation(0.25F))
                        .texOffs(64, 40).addBox(-3.6F, 9.0F, -3.3F, 7.2F, 6.0F, 6.6F, new CubeDeformation(0.15F)),
                PartPose.ZERO);
        // Massive winged white-and-gold pauldrons
        rightArm.addOrReplaceChild("paladin_pauldron_r",
                CubeListBuilder.create()
                        .texOffs(100, 24).addBox(-4.8F, -3.8F, -3.4F, 6.0F, 5.8F, 6.8F, new CubeDeformation(0.25F))
                        .texOffs(102, 40).addBox(-5.8F, -4.6F, -2.0F, 2.2F, 2.6F, 4.0F),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("paladin_pauldron_l",
                CubeListBuilder.create()
                        .texOffs(100, 24).mirror().addBox(-1.2F, -3.8F, -3.4F, 6.0F, 5.8F, 6.8F, new CubeDeformation(0.25F))
                        .texOffs(102, 40).mirror().addBox(3.6F, -4.6F, -2.0F, 2.2F, 2.6F, 4.0F),
                PartPose.ZERO);
    }

    // 6. RANGER ("Pembaca Angin"): Layered woodland hood, fur collar, back quiver with feathered arrows
    private static void buildRanger(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Deep woodland scout hood + overhanging brow + back tail
        head.addOrReplaceChild("ranger_hood",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-5.0F, -9.2F, -5.4F, 10.0F, 3.0F, 10.8F, new CubeDeformation(0.15F))
                        .texOffs(64, 16).addBox(-3.2F, -8.2F, 4.6F, 6.4F, 5.2F, 2.4F),
                PartPose.ZERO);
        // Fur-trimmed cloak collar + diagonal back quiver with feathered arrows
        body.addOrReplaceChild("ranger_collar",
                CubeListBuilder.create().texOffs(64, 28).addBox(-5.6F, -0.4F, -3.4F, 11.2F, 3.6F, 6.8F, new CubeDeformation(0.2F)),
                PartPose.ZERO);
        body.addOrReplaceChild("ranger_quiver",
                CubeListBuilder.create()
                        .texOffs(102, 26).addBox(-1.8F, -1.0F, 2.8F, 3.6F, 9.6F, 2.8F)
                        .texOffs(106, 14).addBox(-1.4F, -3.6F, 3.2F, 1.0F, 3.0F, 1.0F)
                        .texOffs(112, 14).addBox(0.2F, -3.2F, 3.4F, 1.0F, 2.8F, 1.0F)
                        .texOffs(118, 14).addBox(-0.6F, -4.0F, 4.0F, 1.0F, 3.2F, 1.0F),
                PartPose.offsetAndRotation(1.6F, 1.2F, 0.2F, 0.08F, 0.0F, 0.36F));
        // Woodland leather & fur shoulder guards
        rightArm.addOrReplaceChild("ranger_shoulder_r",
                CubeListBuilder.create().texOffs(102, 42).addBox(-3.8F, -2.8F, -2.9F, 4.8F, 4.4F, 5.8F, new CubeDeformation(0.18F)),
                PartPose.ZERO);
        leftArm.addOrReplaceChild("ranger_shoulder_l",
                CubeListBuilder.create().texOffs(102, 42).mirror().addBox(-1.0F, -2.8F, -2.9F, 4.8F, 4.4F, 5.8F, new CubeDeformation(0.18F)),
                PartPose.ZERO);
    }

    // 7. ROGUE ("Bayangan Dermaga"): Sleek angled assassin cowl, high collar scarf, asymmetric shoulder knife-guards
    private static void buildRogue(PartDefinition head, PartDefinition body, PartDefinition rightArm, PartDefinition leftArm) {
        // Pointed shadow cowl
        head.addOrReplaceChild("rogue_cowl",
                CubeListBuilder.create()
                        .texOffs(64, 0).addBox(-4.8F, -9.2F, -5.2F, 9.6F, 2.8F, 10.4F, new CubeDeformation(0.15F))
                        .texOffs(64, 15).addBox(-2.6F, -8.2F, 4.4F, 5.2F, 4.6F, 2.6F),
                PartPose.ZERO);
        // Shadow scarf wrap + twin trailing tail ribbons
        body.addOrReplaceChild("rogue_scarf",
                CubeListBuilder.create()
                        .texOffs(64, 28).addBox(-5.0F, -0.8F, -3.5F, 10.0F, 3.0F, 7.0F, new CubeDeformation(0.2F))
                        .texOffs(64, 42).addBox(-3.2F, 1.8F, 3.0F, 2.4F, 10.0F, 1.0F)
                        .texOffs(74, 42).addBox(0.8F, 1.8F, 3.0F, 2.4F, 8.5F, 1.0F),
                PartPose.rotation(0.14F, 0.0F, 0.0F));
        // Sleek asymmetric shoulder blades
        rightArm.addOrReplaceChild("rogue_shoulder_r",
                CubeListBuilder.create().texOffs(102, 28).addBox(-4.0F, -2.8F, -2.8F, 4.8F, 4.0F, 5.6F, new CubeDeformation(0.15F)),
                PartPose.rotation(0.0F, 0.0F, 0.14F));
        leftArm.addOrReplaceChild("rogue_shoulder_l",
                CubeListBuilder.create().texOffs(102, 28).mirror().addBox(-0.8F, -2.6F, -2.8F, 4.6F, 3.6F, 5.6F, new CubeDeformation(0.15F)),
                PartPose.rotation(0.0F, 0.0F, -0.14F));
    }

    private HeroArmorModels() {}
}
