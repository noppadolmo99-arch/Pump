"""
บอทประกาศสำหรับ Discord Server
=================================
วิธีใช้งาน:
1. ติดตั้งไลบรารีที่จำเป็น (ดูวิธีด้านล่าง)
2. ใส่ TOKEN ของบอทในไฟล์ .env (ห้ามใส่ตรงๆ ในโค้ด เพื่อความปลอดภัย)
3. รันไฟล์นี้ใน PyCharm

คำสั่งในบอท:
- !ประกาศ <ข้อความ>   -> ส่งประกาศไปยังห้องที่ตั้งไว้ (ANNOUNCEMENT_CHANNEL_ID)
- !ping               -> เช็คว่าบอทออนไลน์อยู่ไหม
"""

import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# โหลดค่าจากไฟล์ .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# ===== ตั้งค่าตรงนี้ =====
ANNOUNCEMENT_CHANNEL_ID = 1531271067627421759  # เปลี่ยนเป็น ID ห้องประกาศของคุณ
MENTION_ROLE_ID = None  # ถ้าอยากแท็ก role ตอนประกาศ ใส่ ID role ตรงนี้ (หรือปล่อย None)
# =========================

intents = discord.Intents.default()
intents.message_content = True  # จำเป็นต้องเปิดใน Discord Developer Portal ด้วย

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"✅ บอทออนไลน์แล้ว: {bot.user}")


@bot.command(name="ping")
async def ping(ctx):
    await ctx.send("🏓 Pong! บอทพร้อมใช้งาน")


@bot.command(name="ประกาศ", aliases=["announce"])
@commands.has_permissions(manage_messages=True)  # จำกัดสิทธิ์ให้เฉพาะแอดมิน/ผู้ดูแล
async def announce(ctx, *, message: str):
    channel = bot.get_channel(ANNOUNCEMENT_CHANNEL_ID)
    if channel is None:
        await ctx.send("❌ ไม่พบห้องประกาศ กรุณาตรวจสอบ ANNOUNCEMENT_CHANNEL_ID")
        return

    embed = discord.Embed(
        title="📢 ประกาศ",
        description=message,
        color=discord.Color.blue(),
    )
    embed.set_footer(text=f"ประกาศโดย {ctx.author.display_name}")

    mention_text = ""
    if MENTION_ROLE_ID:
        mention_text = f"<@&{MENTION_ROLE_ID}>"

    await channel.send(content=mention_text, embed=embed)
    await ctx.send("✅ ส่งประกาศเรียบร้อยแล้ว!")


@announce.error
async def announce_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ คุณไม่มีสิทธิ์ใช้คำสั่งนี้")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ กรุณาพิมพ์ข้อความประกาศด้วย เช่น `!ประกาศ วันนี้มีกิจกรรมพิเศษ!`")


if __name__ == "__main__":
    if not TOKEN:
        raise ValueError("ไม่พบ DISCORD_TOKEN กรุณาตั้งค่าในไฟล์ .env")
    bot.run(TOKEN)
