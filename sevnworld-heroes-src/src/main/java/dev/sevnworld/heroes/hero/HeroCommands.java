package dev.sevnworld.heroes.hero;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import java.util.Collection;
import dev.sevnworld.heroes.reward.RewardManager;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.commands.arguments.ResourceLocationArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/**
 * /hero                       open selection (if not chosen) or show your hero
 * /hero select &lt;hero&gt;          choose once
 * /hero set &lt;players&gt; &lt;hero&gt;  admin: force a hero
 * /hero reset &lt;players&gt;       admin: clear the choice so they can choose again
 * /hero codex                 open the Legendary Codex
 * /hero rewards               list guaranteed rewards and which are claimed
 * /hero rewards reset &lt;players&gt; admin: forget claims (for testing)
 */
public final class HeroCommands {

    private static final SuggestionProvider<CommandSourceStack> HEROES =
            (ctx, b) -> SharedSuggestionProvider.suggestResource(HeroRegistry.all().keySet(), b);

    public static void register(RegisterCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> d = event.getDispatcher();
        d.register(Commands.literal("hero")
                .executes(HeroCommands::open)
                .then(Commands.literal("select")
                        .then(Commands.argument("hero", ResourceLocationArgument.id()).suggests(HEROES)
                                .executes(ctx -> selectSelf(ctx, ResourceLocationArgument.getId(ctx, "hero")))))
                .then(Commands.literal("set").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("players", EntityArgument.players())
                                .then(Commands.argument("hero", ResourceLocationArgument.id()).suggests(HEROES)
                                        .executes(HeroCommands::adminSet))))
                .then(Commands.literal("reset").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("players", EntityArgument.players())
                                .executes(HeroCommands::adminReset)))
                .then(Commands.literal("codex").executes(ctx -> {
                    net.neoforged.neoforge.network.PacketDistributor.sendToPlayer(ctx.getSource().getPlayerOrException(),
                            dev.sevnworld.heroes.network.HeroPayloads.OpenCodex.INSTANCE);
                    return 1;
                }))
                .then(Commands.literal("rewards")
                        .executes(HeroCommands::listRewards)
                        .then(Commands.literal("reset").requires(s -> s.hasPermission(2))
                                .then(Commands.argument("players", EntityArgument.players())
                                        .executes(HeroCommands::resetRewards))))
                .then(Commands.literal("kit").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("hero", ResourceLocationArgument.id()).suggests(HEROES)
                                .executes(HeroCommands::giveKit))));
    }

    private static int open(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        var hero = HeroSelectionManager.heroOf(player);
        if (hero.isEmpty()) {
            HeroEvents.prompt(player);
        } else {
            ctx.getSource().sendSuccess(() -> Component.translatable("message.sevnworld_heroes.current",
                    HeroSelectionManager.heroName(hero.get()).withStyle(ChatFormatting.GOLD)), false);
        }
        return 1;
    }

    private static int selectSelf(CommandContext<CommandSourceStack> ctx, ResourceLocation id) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        return switch (HeroSelectionManager.select(player, id, false)) {
            case OK -> 1;
            case ALREADY_CHOSEN -> fail(ctx, "message.sevnworld_heroes.already_chosen");
            case UNKNOWN_HERO -> fail(ctx, "message.sevnworld_heroes.unknown");
        };
    }

    private static int adminSet(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ResourceLocation id = ResourceLocationArgument.getId(ctx, "hero");
        if (HeroRegistry.get(id).isEmpty()) return fail(ctx, "message.sevnworld_heroes.unknown");
        Collection<ServerPlayer> players = EntityArgument.getPlayers(ctx, "players");
        players.forEach(p -> HeroSelectionManager.select(p, id, true));
        ctx.getSource().sendSuccess(() -> Component.translatable("message.sevnworld_heroes.admin_set",
                players.size(), HeroSelectionManager.heroName(id)), true);
        return players.size();
    }

    private static int adminReset(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        Collection<ServerPlayer> players = EntityArgument.getPlayers(ctx, "players");
        players.forEach(HeroSelectionManager::reset);
        ctx.getSource().sendSuccess(() -> Component.translatable("message.sevnworld_heroes.admin_reset",
                players.size()), true);
        return players.size();
    }

    private static int listRewards(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        var claimed = player.getData(dev.sevnworld.heroes.registry.ModAttachments.HERO_DATA).claimedRewards();
        ctx.getSource().sendSuccess(() -> Component.translatable("message.sevnworld_heroes.rewards.header")
                .withStyle(ChatFormatting.GOLD), false);
        for (var e : RewardManager.list()) {
            boolean done = claimed.contains(e.getKey());
            Component piece = Component.translatable("piece.sevnworld_heroes." + e.getValue().piece());
            Component line = Component.literal(done ? " ✔ " : " ○ ")
                    .withStyle(done ? ChatFormatting.GREEN : ChatFormatting.DARK_GRAY)
                    .append(RewardManager.milestoneName(e.getKey()).withStyle(done ? ChatFormatting.GRAY : ChatFormatting.WHITE))
                    .append(Component.literal(" → ").withStyle(ChatFormatting.DARK_GRAY))
                    .append(piece.copy().withStyle(ChatFormatting.LIGHT_PURPLE));
            ctx.getSource().sendSuccess(() -> line, false);
        }
        if (HeroSelectionManager.heroOf(player).isEmpty()) {
            ctx.getSource().sendSuccess(() -> Component.translatable("message.sevnworld_heroes.rewards.no_hero")
                    .withStyle(ChatFormatting.YELLOW), false);
        }
        return 1;
    }

    private static int resetRewards(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        Collection<ServerPlayer> players = EntityArgument.getPlayers(ctx, "players");
        players.forEach(RewardManager::resetClaims);
        ctx.getSource().sendSuccess(() -> Component.translatable("message.sevnworld_heroes.rewards.reset",
                players.size()), true);
        return players.size();
    }

    private static int giveKit(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        ResourceLocation id = ResourceLocationArgument.getId(ctx, "hero");
        var items = dev.sevnworld.heroes.registry.LegendaryItemRegistry.byHero().get(id.getPath());
        if (items == null || items.size() < 5) return fail(ctx, "message.sevnworld_heroes.unknown");
        net.minecraft.world.entity.EquipmentSlot[] slots = {
                net.minecraft.world.entity.EquipmentSlot.HEAD,
                net.minecraft.world.entity.EquipmentSlot.CHEST,
                net.minecraft.world.entity.EquipmentSlot.LEGS,
                net.minecraft.world.entity.EquipmentSlot.FEET
        };
        for (int i = 0; i < 4; i++) {
            player.setItemSlot(slots[i], new net.minecraft.world.item.ItemStack(items.get(i).get()));
        }
        var weaponStack = new net.minecraft.world.item.ItemStack(items.get(4).get());
        if (!player.getInventory().add(weaponStack)) {
            player.drop(weaponStack, false);
        }
        if (id.getPath().equals("ranger")) {
            player.getInventory().add(new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.ARROW, 64));
        }
        HeroSelectionManager.select(player, id, true);
        SetBonusHandler.refresh(player, true);
        ctx.getSource().sendSuccess(() -> Component.literal("Equipped Legendary kit: ")
                .append(HeroSelectionManager.heroName(id).withStyle(ChatFormatting.GOLD)), true);
        return 1;
    }

    private static int fail(CommandContext<CommandSourceStack> ctx, String key) {
        ctx.getSource().sendFailure(Component.translatable(key));
        return 0;
    }

    private HeroCommands() {}
}
