package dev.sevnworld.heroes.registry;

import dev.sevnworld.heroes.SevnHeroes;
import dev.sevnworld.heroes.forge.LegendaryForgeMenu;
import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModMenus {
    public static final DeferredRegister<MenuType<?>> REGISTER = DeferredRegister.create(Registries.MENU, SevnHeroes.MODID);

    public static final Supplier<MenuType<LegendaryForgeMenu>> LEGENDARY_FORGE = REGISTER.register("legendary_forge",
            () -> new MenuType<>(LegendaryForgeMenu::new, FeatureFlags.VANILLA_SET));

    private ModMenus() {}
}
