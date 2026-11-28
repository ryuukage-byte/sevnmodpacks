package dev.sevnworld.heroes.forge;

import dev.sevnworld.heroes.network.HeroPayloads;
import dev.sevnworld.heroes.registry.ModBlocks;
import dev.sevnworld.heroes.registry.ModComponents;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.ResultContainer;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Legendary Forge: equipment + material -> the same item one tier higher.
 *
 * <p>The result is only ever computed on the server ({@link #createResult}); the client's copy
 * of the menu just mirrors slots the server sends. Taking the result re-checks the cost, so a
 * modified client can at most ask, never upgrade for free.
 */
public class LegendaryForgeMenu extends AbstractContainerMenu {
    public static final int EQUIPMENT = 0, MATERIAL = 1, RESULT = 2;

    /** Why there is (or is not) a result; shown by the screen. */
    public enum Status { EMPTY, READY, MAX_TIER, NOT_LEGENDARY, NO_RECIPE, NEED_MATERIAL, NEED_LEVELS }

    private final ContainerLevelAccess access;
    private final Player player;
    private final Container input = new SimpleContainer(2) {
        @Override
        public void setChanged() {
            super.setChanged();
            slotsChanged(this);
        }
    };
    private final ResultContainer result = new ResultContainer();
    private ForgeTierRegistry.Cost currentCost;

    /** Client constructor (MenuType factory). */
    public LegendaryForgeMenu(int id, Inventory inv) {
        this(id, inv, ContainerLevelAccess.NULL);
    }

    public LegendaryForgeMenu(int id, Inventory inv, ContainerLevelAccess access) {
        super(dev.sevnworld.heroes.registry.ModMenus.LEGENDARY_FORGE.get(), id);
        this.access = access;
        this.player = inv.player;

        addSlot(new Slot(input, EQUIPMENT, 27, 47) {
            @Override public boolean mayPlace(ItemStack stack) { return stack.has(ModComponents.LEGENDARY.get()); }
            @Override public int getMaxStackSize() { return 1; }
        });
        addSlot(new Slot(input, MATERIAL, 76, 47));
        addSlot(new Slot(result, 0, 134, 47) {
            @Override public boolean mayPlace(ItemStack stack) { return false; }
            @Override public boolean mayPickup(Player p) { return canTake(p); }
            @Override public void onTake(Player p, ItemStack stack) { take(p); }
        });

        for (int row = 0; row < 3; row++)
            for (int col = 0; col < 9; col++)
                addSlot(new Slot(inv, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
        for (int col = 0; col < 9; col++) addSlot(new Slot(inv, col, 8 + col * 18, 142));
    }

    @Override
    public void slotsChanged(Container container) {
        super.slotsChanged(container);
        if (container == input) createResult();
    }

    private void createResult() {
        if (!(player instanceof ServerPlayer serverPlayer)) return; // server decides, always
        Status status = compute();
        broadcastChanges();
        ForgeTierRegistry.Cost cost = currentCost;
        PacketDistributor.sendToPlayer(serverPlayer, new HeroPayloads.ForgeInfo(containerId, status.ordinal(),
                cost == null ? ItemStack.EMPTY : new ItemStack(cost.material(), cost.count()),
                cost == null ? 0 : cost.levels()));
    }

    private Status compute() {
        result.setItem(0, ItemStack.EMPTY);
        currentCost = null;
        ItemStack equipment = input.getItem(EQUIPMENT);
        ItemStack material = input.getItem(MATERIAL);
        if (equipment.isEmpty()) return Status.EMPTY;
        ModComponents.LegendaryInfo info = equipment.get(ModComponents.LEGENDARY.get());
        if (info == null) return Status.NOT_LEGENDARY;
        int target = info.tier() + 1;
        if (target >= ModComponents.LegendaryInfo.TIER_KEYS.length) return Status.MAX_TIER;
        ForgeTierRegistry.Cost cost = ForgeTierRegistry.costFor(target);
        if (cost == null) return Status.NO_RECIPE;
        currentCost = cost;
        if (!material.is(cost.material()) || material.getCount() < cost.count()) return Status.NEED_MATERIAL;

        result.setItem(0, upgraded(equipment, info, target));
        return hasLevels(player, cost) ? Status.READY : Status.NEED_LEVELS;
    }

    /** Same stack (enchantments, name, everything kept), one tier up, fully repaired. */
    static ItemStack upgraded(ItemStack equipment, ModComponents.LegendaryInfo info, int target) {
        ItemStack out = equipment.copyWithCount(1);
        out.set(ModComponents.LEGENDARY.get(), new ModComponents.LegendaryInfo(info.hero(), info.piece(), target));
        out.setDamageValue(0);
        if (target == ModComponents.LegendaryInfo.TIER_KEYS.length - 1) out.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
        return out;
    }

    private static boolean hasLevels(Player p, ForgeTierRegistry.Cost cost) {
        return p.getAbilities().instabuild || p.experienceLevel >= cost.levels();
    }

    private boolean canTake(Player p) {
        ForgeTierRegistry.Cost cost = currentCost;
        return cost != null && !result.getItem(0).isEmpty() && hasLevels(p, cost);
    }

    private void take(Player p) {
        ForgeTierRegistry.Cost cost = currentCost;
        if (cost == null) return;
        if (!p.getAbilities().instabuild) p.giveExperienceLevels(-cost.levels());
        if (p instanceof ServerPlayer sp) {
            dev.sevnworld.heroes.hero.QuestHooks.complete(sp, dev.sevnworld.heroes.hero.QuestHooks.AWAKENED);
            if (cost.tier() == ModComponents.LegendaryInfo.TIER_KEYS.length - 1) {
                dev.sevnworld.heroes.hero.QuestHooks.complete(sp, dev.sevnworld.heroes.hero.QuestHooks.TRANSCENDENT);
            }
        }
        input.getItem(MATERIAL).shrink(cost.count());
        input.setItem(EQUIPMENT, ItemStack.EMPTY); // triggers createResult for the leftovers
        access.execute((level, pos) -> {
            level.playSound(null, pos, SoundEvents.SMITHING_TABLE_USE, SoundSource.BLOCKS, 1.0f, 0.8f);
            level.playSound(null, pos, SoundEvents.BEACON_POWER_SELECT, SoundSource.BLOCKS, 0.6f, 1.4f);
            if (level instanceof ServerLevel sl) {
                sl.sendParticles(ParticleTypes.ENCHANT, pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 40, 0.4, 0.4, 0.4, 0.5);
            }
        });
    }

    @Override
    public ItemStack quickMoveStack(Player p, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) return ItemStack.EMPTY;
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        int invStart = 3, invEnd = slots.size();
        if (index == RESULT) {
            if (!canTake(p) || !moveItemStackTo(stack, invStart, invEnd, true)) return ItemStack.EMPTY;
            slot.onTake(p, copy);
            return copy;
        } else if (index < invStart) {
            if (!moveItemStackTo(stack, invStart, invEnd, false)) return ItemStack.EMPTY;
        } else if (stack.has(ModComponents.LEGENDARY.get()) && !slots.get(EQUIPMENT).hasItem()) {
            if (!moveItemStackTo(stack, EQUIPMENT, EQUIPMENT + 1, false)) return ItemStack.EMPTY;
        } else if (!moveItemStackTo(stack, MATERIAL, MATERIAL + 1, false)) {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) slot.setByPlayer(ItemStack.EMPTY); else slot.setChanged();
        return copy;
    }

    @Override
    public void removed(Player p) {
        super.removed(p);
        access.execute((level, pos) -> clearContainer(p, input));
    }

    @Override
    public boolean stillValid(Player p) {
        return stillValid(access, p, ModBlocks.LEGENDARY_FORGE.get());
    }
}
