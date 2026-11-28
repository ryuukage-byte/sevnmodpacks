package dev.sevnworld.heroes;

import com.mojang.logging.LogUtils;
import dev.sevnworld.heroes.hero.HeroCommands;
import dev.sevnworld.heroes.hero.HeroEvents;
import dev.sevnworld.heroes.hero.HeroPassiveHandler;
import dev.sevnworld.heroes.network.HeroNetworkHandler;
import dev.sevnworld.heroes.registry.ModAttachments;
import dev.sevnworld.heroes.registry.ModAttributes;
import dev.sevnworld.heroes.registry.ModComponents;
import dev.sevnworld.heroes.registry.ModCreativeTabs;
import dev.sevnworld.heroes.registry.LegendaryItemRegistry;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import org.slf4j.Logger;

/**
 * SevnWorld Legendary Heroes.
 *
 * <p>Phases 1-7 of the Legendary Hero System contract: data-driven hero registry, persistent
 * player data, hero selection with passive bonuses, the 35 Legendary Equipment items, set
 * bonuses with Resonance, signature weapon abilities, guaranteed single-claim rewards, Legendary Forge tier upgrades, and the Codex.
 * Everything that changes game state is decided on the logical server.
 */
@Mod(SevnHeroes.MODID)
public final class SevnHeroes {
    public static final String MODID = "sevnworld_heroes";
    public static final Logger LOG = LogUtils.getLogger();

    public SevnHeroes(IEventBus modBus) {
        ModAttributes.REGISTER.register(modBus);
        ModComponents.REGISTER.register(modBus);
        ModAttachments.REGISTER.register(modBus);
        LegendaryItemRegistry.ARMOR_MATERIALS.register(modBus);
        LegendaryItemRegistry.ITEMS.register(modBus);
        dev.sevnworld.heroes.registry.ModBlocks.BLOCKS.register(modBus);
        dev.sevnworld.heroes.registry.ModBlocks.ITEMS.register(modBus);
        dev.sevnworld.heroes.registry.ModMenus.REGISTER.register(modBus);
        ModCreativeTabs.REGISTER.register(modBus);

        modBus.addListener(ModAttributes::attachToPlayers);
        modBus.addListener(HeroNetworkHandler::register);

        NeoForge.EVENT_BUS.register(HeroEvents.class);
        NeoForge.EVENT_BUS.register(HeroPassiveHandler.class);
        NeoForge.EVENT_BUS.register(dev.sevnworld.heroes.hero.SetBonusHandler.class);
        NeoForge.EVENT_BUS.register(dev.sevnworld.heroes.reward.RewardManager.class);
        NeoForge.EVENT_BUS.register(dev.sevnworld.heroes.forge.TierStatHandler.class);
        NeoForge.EVENT_BUS.register(dev.sevnworld.heroes.codex.CodexManager.class);
        NeoForge.EVENT_BUS.addListener(HeroCommands::register);
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MODID, path);
    }
}
