package dev.sevnworld.heroes.registry;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.forge.LegendaryForgeBlock;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModBlocks {
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(SevnHeroes.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(SevnHeroes.MODID);

    public static final DeferredBlock<LegendaryForgeBlock> LEGENDARY_FORGE = BLOCKS.register("legendary_forge",
            () -> new LegendaryForgeBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.COLOR_BLACK)
                    .strength(5.0f, 1200.0f)
                    .requiresCorrectToolForDrops()
                    .sound(SoundType.ANVIL)
                    .lightLevel(s -> 7)));

    public static final DeferredItem<BlockItem> LEGENDARY_FORGE_ITEM = ITEMS.register("legendary_forge",
            () -> new BlockItem(LEGENDARY_FORGE.get(), new Item.Properties().rarity(Rarity.EPIC)));

    private ModBlocks() {}
}
