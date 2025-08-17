import os
import re
import json
import discord
from pathlib import Path
from datetime import datetime, timedelta
from discord.ext import commands, tasks

# ---- Intents / Bot ----
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ---- Állapot + tartós tárolás ----
reminders = []  # elemek: (target_time: datetime, channel_id: int, role_id: int, uzenet: str)
STORE = Path("reminders.json")

def save_reminders():
    """Emlékeztetők mentése JSON-ba (restart-túlélő)."""
    data = [
        {
            "target_time": t.isoformat(),
            "channel_id": ch,
            "role_id": role,
            "uzenet": msg,
        }
        for (t, ch, role, msg) in reminders
    ]
    STORE.write_text(json.dumps(data, ensure_ascii=False))

def load_reminders():
    """Emlékeztetők betöltése induláskor."""
    if STORE.exists():
        try:
            data = json.loads(STORE.read_text() or "[]")
            for item in data:
                reminders.append((
                    datetime.fromisoformat(item["target_time"]),
                    int(item["channel_id"]),
                    int(item["role_id"]),
                    item["uzenet"],
                ))
        except Exception:
            # ha sérült a fájl, nem dől össze a bot
            pass

# ---- Segédfüggvények ----
def parse_time(time_str: str):
    """
    Elfogadott formátumok: "7 nap", "3 óra", "15 perc" (szóköz opcionális).
    """
    match = re.match(r"^\s*(\d+)\s*(nap|óra|perc)\s*$", time_str, re.IGNORECASE)
    if not match:
        return None
    value = int(match.group(1))
    unit = match.group(2).lower()
    if unit == "nap":
        return timedelta(days=value)
    if unit == "óra":
        return timedelta(hours=value)
    if unit == "perc":
        return timedelta(minutes=value)
    return None

# ---- Események / Parancsok ----
@bot.event
async def on_ready():
    print(f"Bejelentkezve mint {bot.user} (id: {bot.user.id})")
    load_reminders()
    if not reminder_check.is_running():
        reminder_check.start()

@bot.command(name="emlékeztető")
async def emlekezteto(ctx, ido: str, role: discord.Role, *, uzenet: str = "Emlékeztető!"):
    """
    Használat: !emlékeztető <idő> <@rang> <szöveg>
    pl.: !emlékeztető 15 perc @ValamiRang Igyál vizet!
    """
    delta = parse_time(ido)
    if not delta:
        await ctx.send("Hibás időformátum! Példák: `7 nap`, `3 óra`, `15 perc`")
        return

    target_time = datetime.utcnow() + delta
    reminders.append((target_time, ctx.channel.id, role.id, uzenet))
    save_reminders()
    await ctx.send(f"⏰ Emlékeztető beállítva {ido} múlva!")

# ---- Háttérfeladat ----
@tasks.loop(seconds=60, reconnect=True)
async def reminder_check():
    now = datetime.utcnow()
    changed = False

    # másolaton iterálunk, hogy közben törölhessünk
    for item in reminders[:]:
        target_time, channel_id, role_id, uzenet = item
        if now >= target_time:
            channel = bot.get_channel(channel_id)
            if channel is None:
                # lehet, hogy a bot már nincs azon a csatornán/szerveren
                reminders.remove(item)
                changed = True
                continue

            role = None
            try:
                role = channel.guild.get_role(role_id)
            except Exception:
                pass

            try:
                mention = role.mention if role else "@everyone"
                await channel.send(f"{mention} {uzenet}")
            except discord.Forbidden:
                # nincs jogosultság írni / pingelni
                pass
            except Exception:
                # bármilyen más hiba esetén se álljon le a loop
                pass

            reminders.remove(item)
            changed = True

    if changed:
        save_reminders()

# ---- Indítás ----
token = os.getenv("DISCORD_TOKEN")
if token:
    bot.run(token)
else:
    print("❌ Nincs DISCORD_TOKEN beállítva!")
