// Crafting Recipe for Dark Knight Sword (KubeJS 1.21.1)
ServerEvents.recipes(event => {
    event.shaped(
        Item.of('kubejs:dark_knight_sword', 1),
        [
            ' A ',
            'COC',
            ' NS'
        ],
        {
            A: 'minecraft:amethyst_shard',
            C: 'minecraft:crying_obsidian',
            O: 'minecraft:obsidian',
            N: 'minecraft:netherite_sword',
            S: 'minecraft:nether_star'
        }
    ).id('kubejs:dark_knight_sword_crafting')
})
