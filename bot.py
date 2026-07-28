import os
from dotenv import load_dotenv
import discord
from discord.ext import commands

load_dotenv()
TOKEN = os.getenv("WHITELIST_BOT_TOKEN")

ADMIN_CHANNEL_ID = 1531565993334407178  # <-- แก้เป็น ID ห้องแอดมินจริงของคุณ
ADMIN_CHANNEL_ID = 1531566018231664740  # <-- ใส่ ID ห้อง "ยืนยันไวริสให้ปชช"

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


# ---------- Modal (ฟอร์มกรอกข้อมูล) ----------
class WhitelistModal(discord.ui.Modal, title="กรอกข้อมูลของท่าน"):
    name = discord.ui.TextInput(
        label="ชื่อนามสกุล",
        placeholder="กรอกชื่อนามสกุล",
        required=True,
        max_length=100
    )
    age = discord.ui.TextInput(
        label="อายุ",
        placeholder="กรอกอายุ",
        required=True,
        max_length=3
    )
    gender = discord.ui.TextInput(
        label="เพศ M/F",
        placeholder="กรอกตรงนี้",
        required=True,
        max_length=1
    )
    steam_link = discord.ui.TextInput(
        label="Link Steam",
        placeholder="กรอก link steam",
        required=True,
        style=discord.TextStyle.short
    )

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📋 คำขอ Whitelist ใหม่",
            color=discord.Color.blurple()
        )
        embed.add_field(name="ผู้ส่ง", value=interaction.user.mention, inline=False)
        embed.add_field(name="ชื่อนามสกุล", value=self.name.value, inline=False)
        embed.add_field(name="อายุ", value=self.age.value, inline=True)
        embed.add_field(name="เพศ", value=self.gender.value, inline=True)
        embed.add_field(name="Steam", value=self.steam_link.value, inline=False)

        admin_channel = interaction.guild.get_channel(ADMIN_CHANNEL_ID)
        await admin_channel.send(embed=embed, view=ApproveView(interaction.user.id))

        await interaction.response.send_message(
            "✅ ส่งข้อมูลเรียบร้อยแล้ว รอแอดมินตรวจสอบครับ", ephemeral=True
        )


# ---------- View (ปุ่มให้กดเปิดฟอร์ม) ----------
class WhitelistView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="ยืนยันตัวตน", style=discord.ButtonStyle.success, custom_id="whitelist_button")
    async def open_form(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(WhitelistModal())


# ---------- ปุ่มอนุมัติ/ปฏิเสธ ฝั่งแอดมิน ----------
class ApproveView(discord.ui.View):
    def __init__(self, applicant_id: int):
        super().__init__(timeout=None)
        self.applicant_id = applicant_id

    @discord.ui.button(label="อนุมัติ", style=discord.ButtonStyle.success)
    async def approve(self, interaction: discord.Interaction, button: discord.ui.Button):
        member = interaction.guild.get_member(self.applicant_id)
        role = discord.utils.get(interaction.guild.roles, name="Whitelisted")
        if member and role:
            await member.add_roles(role)
        await interaction.response.send_message(f"อนุมัติ {member.mention} แล้ว ✅")

    @discord.ui.button(label="ปฏิเสธ", style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("ปฏิเสธคำขอนี้แล้ว ❌")


# ---------- คำสั่งส่งฟอร์มลงห้อง ----------
@bot.command()
@commands.has_permissions(administrator=True)
async def setupwhitelist(ctx):
    embed = discord.Embed(
        description="⚠️ กรุณากรอกแบบฟอร์มนี้จะถูกส่งไปยัง Admin อย่าแบ่งปันรหัสผ่านหรือข้อมูลอื่นๆ ที่ละเอียดอ่อน",
        color=discord.Color.orange()
    )
    embed.set_image(url="https://cdn.discordapp.com/attachments/1501269794421473330/1531572764140638329/B850FAFA-5C39-4316-B78D-082F1E72C276.png?ex=6a69b3ca&is=6a68624a&hm=81644f34b0ad479da0cbee99889c382793711361af03605bfaa7f06ce0f88f1f&")
    await ctx.send(embed=embed, view=WhitelistView())


@bot.event
async def on_ready():
    bot.add_view(WhitelistView())
    print(f"Logged in as {bot.user}")


bot.run(TOKEN)