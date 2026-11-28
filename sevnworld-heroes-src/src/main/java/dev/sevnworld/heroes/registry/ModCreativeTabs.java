package dev.sevnworld.heroes.registry;

import dev.sevnworld.heroes.SevnHeroes;
import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> REGISTER =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, SevnHeroes.MODID);

    public static final Supplier<CreativeModeTab> LEGENDARY = REGISTER.register("legendary", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.sevnworld_heroes.legendary"))
            .icon(() -> new ItemStack(LegendaryItemRegistry.all().get(4).get()))
            .displayItems((params, out) -> {
                out.accept(ModBlocks.LEGENDARY_FORGE_ITEM.get());
                LegendaryItemRegistry.all().forEach(item -> out.accept(item.get()));
            })
            .build());

    private ModCreativeTabs() {}
}
