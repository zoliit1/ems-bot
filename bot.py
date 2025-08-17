import discord
from discord.ext import commands, tasks
import asyncio
import re
import os
from datetime import datetime, timedelta

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

reminders = []

def parse_time(time_str):
    match = re.match(r"(\d+)\s*(nap|óra|perc)", time_str)
    if not match:
        return None
    value, unit = int(match.group(1)), match.group(2)
    if unit == "nap":
        return timedelta(days=value)
    elif unit == "óra":
        return timedelta(hours=value)
    elif unit == "perc":
        return timedelta(minutes=value)
    return None

@bot.event
async def on_ready():
    print(f"Bejelentkezve mint {bot.user}")
    reminder_check.start()

@bot.command()
async def emlékeztető(ctx, idő: str, role: discord.Role, *, üzenet: str = "Emlékeztető!"):
    delta = parse_time(idő)
    if not delta:
        await ctx.send("Hibás időformátum! Példák: `7 nap`, `3 óra`, `15 perc`")
        return
    
    target_time = datetime.utcnow() + delta
    reminders.append((target_time, ctx.channel.id, role.id, üzenet))
    await ctx.send(f"⏰ Emlékeztető beállítva {idő} múlva!")

@tasks.loop(seconds=60)
async def reminder_check():
    now = datetime.utcnow()
    for reminder in reminders[:]:
        target_time, channel_id, role_id, üzenet = reminder
        if now >= target_time:
            channel = bot.get_channel(channel_id)
            role = channel.guild.get_role(role_id)
            if channel:
                await channel.send(f"{role.mention} {üzenet}")
            reminders.remove(reminder)

token = os.getenv("DISCORD_TOKEN")
if token:
    bot.run(token)
else:
    print("❌ Nincs DISCORD_TOKEN beállítva!")
