execute as @a[tag=sevn.pending] at @s run function sevnworld:onboarding/pending
execute as @a[tag=!sevn.pending,advancements={sevnworld:onboarding/first_join=true,sevnworld:onboarding/arrived=false}] run advancement grant @s only sevnworld:onboarding/arrived
