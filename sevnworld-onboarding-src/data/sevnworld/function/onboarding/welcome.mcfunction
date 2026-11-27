execute as @a[tag=sevn.new] at @s run title @s times 20 100 30
execute as @a[tag=sevn.new] at @s run title @s subtitle {"text":"Kepulauan menantimu","color":"aqua"}
execute as @a[tag=sevn.new] at @s run title @s title {"text":"SevnWorld","color":"gold","bold":true}
execute as @a[tag=sevn.new] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1
tellraw @a[tag=sevn.new] ["",{"text":"[Harbor Master] ","color":"gold"},{"text":"Selamat datang, pelaut! Tekan ","color":"white"},{"text":"M","color":"yellow","bold":true},{"text":" untuk peta kepulauan, ","color":"white"},{"text":"L","color":"yellow","bold":true},{"text":" untuk quest Jalan Pelaut. Buka Jurnal Pelaut di tasmu.","color":"white"}]
tag @a[tag=sevn.new] remove sevn.new
