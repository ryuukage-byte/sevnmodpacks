scoreboard objectives add sevn.init dummy
scoreboard objectives add sevn.wait dummy
# Pre-generate the archipelago once per world (needs Chunky). To skip on a server
# whose admin pre-generates manually: /scoreboard players set #pregen sevn.init 1
execute unless score #pregen sevn.init matches 1 run function sevnworld:pregen/start
