import discord
from discord import app_commands
from discord.ext import commands
import datetime
import asyncio
import re

TOKEN = "MTQ2Nzg0NjI4NTgxMjgzMDI0OQ.GcYuID.Cxqzv15ik7nJcYw--lWyTOk9hhXxzFYw58FhIY"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

def parse_time(time_str):
    if not time_str: return 0
    regex = re.compile(r"(\d+)([smhdw])")
    matches = regex.findall(time_str.lower())
    total = 0
    for v, u in matches:
        v = int(v)
        if u == "s": total += v
        elif u == "m": total += v * 60
        elif u == "h": total += v * 3600
        elif u == "d": total += v * 86400
    return total

@bot.event
async def on_ready():
    print(f"Koil Admin Loaded: {bot.user}")

@bot.command()
async def sync(ctx):
    if ctx.author.id != ctx.guild.owner_id: return
    try:
        bot.tree.copy_global_to(guild=ctx.guild)
        await bot.tree.sync(guild=ctx.guild)
        await ctx.send("Koil System Synced.")
    except:
        await ctx.send("Sync Error.")

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("ACCESS DENIED", ephemeral=True)
    elif isinstance(error, app_commands.BotMissingPermissions):
        await interaction.response.send_message("BOT ERROR (Check my role)", ephemeral=True)
    else:
        try:
            await interaction.response.send_message(f"Error: {error}", ephemeral=True)
        except:
            pass

@bot.tree.command(name="kick", description="Kick user")
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "Koil Kick"):
    if not interaction.user.guild_permissions.kick_members:
        await interaction.response.send_message("PERMISSION DENIED", ephemeral=True)
        return
    
    if member.top_role >= interaction.guild.me.top_role:
        await interaction.response.send_message("ERROR: My role is too low.", ephemeral=True)
        return

    try:
        await member.kick(reason=reason)
        embed = discord.Embed(title="KOIL // KICK", description=f"Target: {member.mention}\nReason: {reason}", color=discord.Color.red())
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"Failed: {e}", ephemeral=True)

@bot.tree.command(name="ban", description="Ban user")
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "Koil Ban"):
    if not interaction.user.guild_permissions.ban_members:
        await interaction.response.send_message("PERMISSION DENIED", ephemeral=True)
        return

    if member.top_role >= interaction.guild.me.top_role:
        await interaction.response.send_message("ERROR: My role is too low.", ephemeral=True)
        return

    try:
        await member.ban(reason=reason)
        embed = discord.Embed(title="KOIL // BAN", description=f"Target: {member.mention}\nReason: {reason}", color=discord.Color.dark_red())
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"Failed: {e}", ephemeral=True)

@bot.tree.command(name="mute", description="Mute (10m, 1h)")
@app_commands.describe(time="Ex: 10m, 1h")
async def mute(interaction: discord.Interaction, member: discord.Member, time: str, reason: str = "Koil Mute"):
    if not interaction.user.guild_permissions.moderate_members:
        await interaction.response.send_message("PERMISSION DENIED", ephemeral=True)
        return

    seconds = parse_time(time)
    if seconds <= 0:
        await interaction.response.send_message("Invalid format.", ephemeral=True)
        return

    if seconds > 2419200: seconds = 2419200

    try:
        await member.timeout(datetime.timedelta(seconds=seconds), reason=reason)
        embed = discord.Embed(title="KOIL // MUTE", description=f"Target: {member.mention}\nTime: {time}", color=discord.Color.orange())
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"Failed: {e}", ephemeral=True)

@bot.tree.command(name="unmute", description="Unmute")
async def unmute(interaction: discord.Interaction, member: discord.Member):
    if not interaction.user.guild_permissions.moderate_members:
        await interaction.response.send_message("PERMISSION DENIED", ephemeral=True)
        return
    try:
        await member.timeout(None)
        await interaction.response.send_message(f"🔊 {member.mention} unmuted.")
    except:
        await interaction.response.send_message("Failed.", ephemeral=True)

@bot.tree.command(name="setrank", description="Change Nick & Role")
async def setrank(interaction: discord.Interaction, member: discord.Member, role: discord.Role, nickname: str):
    if not interaction.user.guild_permissions.manage_roles:
        await interaction.response.send_message("PERMISSION DENIED", ephemeral=True)
        return

    if role.position >= interaction.guild.me.top_role.position:
        await interaction.response.send_message("I cannot give this role.", ephemeral=True)
        return

    try:
        await member.edit(nick=nickname)
    except:
        pass

    try:
        await member.add_roles(role)
        embed = discord.Embed(title="KOIL // RANK SET", color=discord.Color.blue())
        embed.add_field(name="User", value=member.mention)
        embed.add_field(name="Role", value=role.mention)
        embed.add_field(name="Nick", value=nickname)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"Error: {e}", ephemeral=True)

@bot.tree.command(name="massrole", description="Give role to ALL members")
async def massrole(interaction: discord.Interaction, role: discord.Role):
    if interaction.user != interaction.guild.owner:
        await interaction.response.send_message("OWNER ONLY", ephemeral=True)
        return

    await interaction.response.send_message(f"Processing... Giving {role.mention} to everyone.")
    
    count = 0
    members = interaction.guild.members
    
    for member in members:
        if member.bot: continue
        if role in member.roles: continue
        
        try:
            await member.add_roles(role)
            count += 1
            await asyncio.sleep(0.5) 
        except:
            continue

    await interaction.channel.send(f"DONE. Given: {count}")

@bot.tree.command(name="clear", description="Clear chat")
async def clear(interaction: discord.Interaction, amount: int):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("PERMISSION DENIED", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    try:
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"Deleted {len(deleted)} messages.", ephemeral=True)
    except:
        await interaction.followup.send("Error.", ephemeral=True)

bot.run(TOKEN)