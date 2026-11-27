scoreboard players add @s sevn.wait 1
execute if score @s sevn.wait matches 60.. unless predicate sevnworld:in_destiny run function sevnworld:onboarding/arrive
execute if entity @s[tag=sevn.pending] if score @s sevn.wait matches 12000.. run function sevnworld:onboarding/arrive
