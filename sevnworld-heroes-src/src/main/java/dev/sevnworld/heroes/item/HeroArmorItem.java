package dev.sevnworld.heroes.item;

import net.minecraft.core.Holder;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;

/**
 * Legendary hero armor piece that carries its hero identifier so the client can bind the
 * corresponding 3D sculpted {@code HumanoidModel} via {@code RegisterClientExtensionsEvent}.
 */
public class HeroArmorItem extends ArmorItem {
    private final String heroId;

    public HeroArmorItem(String heroId, Holder<ArmorMaterial> material, Type type, Properties properties) {
        super(material, type, properties);
        this.heroId = heroId;
    }

    public String heroId() {
        return heroId;
    }
}
