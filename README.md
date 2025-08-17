# Discord Reminder Bot

Ez egy egyszerű Discord emlékeztető bot.

## Funkciók
- !emlékeztető <idő> <@rang> <szöveg>
- Idő lehet: `7 nap`, `3 óra`, `15 perc`
- A megadott idő után a bot pingeli a megadott rangot a csatornában

## Telepítés Railway-en
1. Forkold a repót GitHubon
2. Railway-en új projekt → Deploy from GitHub
3. Állítsd be az env változót: `DISCORD_TOKEN`
4. Indítsd el a botot
