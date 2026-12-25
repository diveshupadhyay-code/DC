"""
cogs/roles.py — Reaction roles, button roles (premium), booster roles.
"""

import re
import discord
from discord.ext import commands

from utils.db import reaction_roles_col, button_roles_col, booster_roles_col
from utils.helpers import BOT_OWNER_ID, ctx_admin, ctx_premium, log_event


class DynamicButtonRole(discord.ui.Button):
    """A single button for one role. custom_id = 'btnrole_<role_id>'"""

    def __init__(self, label: str, role_id: int):
        super().__init__(
            label=label[:80],
            style=discord.ButtonStyle.secondary,
            custom_id=f"btnrole_{role_id}"
        )
        self.role_id = role_id

    async def callback(self, interaction: discord.Interaction):
        role = interaction.guild.get_role(self.role_id)
        if not role:
            return await interaction.response.send_message("Role not found.", ephemeral=True)
        try:
            if role in interaction.user.roles:
                await interaction.user.remove_roles(role, reason="Button Role")
                await interaction.response.send_message(f"Removed **{role.name}**.", ephemeral=True)
            else:
                await interaction.user.add_roles(role, reason="Button Role")
                await interaction.response.send_message(f"Added **{role.name}**.", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("I don't have permission to manage that role.", ephemeral=True)
        except discord.HTTPException:
            await interaction.response.send_message("Failed to update your role. Please try again.", ephemeral=True)


def build_button_view(roles_data: list) -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    for item in roles_data:
        view.add_item(DynamicButtonRole(label=item["label"], role_id=int(item["role_id"])))
    return view


class Roles(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_load(self):
        """Re-register persistent button views across all saved panels on startup."""
        seen_roles = set()
        async for doc in button_roles_col.find({}):
            for item in doc.get("roles", []):
                try:
                    rid = int(item["role_id"])
                except (KeyError, ValueError, TypeError):
                    continue
                if rid not in seen_roles:
                    seen_roles.add(rid)
                    view = discord.ui.View(timeout=None)
                    view.add_item(DynamicButtonRole(label=item.get("label", "Role"), role_id=rid))
                    self.bot.add_view(view)

    def _can_manage_role(self, ctx, role: discord.Role) -> str | None:
        if role.managed or role.is_default():
            return f"**{role.name}** cannot be assigned manually."
        if ctx.author.id != BOT_OWNER_ID and ctx.author.top_role <= role:
            return f"You cannot manage **{role.name}** because it is equal to or higher than your top role."
        if ctx.guild.me.top_role <= role:
            return f"I cannot manage **{role.name}** because it is equal to or higher than my top role."
        return None
        # ── Role add/remove ───────────────────────────────────────────────────────
    @commands.group(invoke_without_command=True)
    @commands.guild_only()
    @ctx_admin()
    async def role(self, ctx):
        """Manage member roles. Sub-commands: add, remove"""
        await ctx.reply("Usage: `,role add @user @role` | `,role remove @user @role`")

    @role.command(name="add")
    @commands.guild_only()
    @ctx_admin()
    async def role_add(self, ctx, member: discord.Member = None, role: discord.Role = None):
        """Add a role to a member."""
        if not member or not role:
            return await ctx.reply("Usage: `,role add @user @role`")
        err = self._can_manage_role(ctx, role)
        if err:
            return await ctx.reply(err)
        await member.add_roles(role, reason=f"Added by {ctx.author}")
        await ctx.reply(f"Added {role.mention} to {member.mention}.")
        await log_event(self.bot, ctx.guild, "role_add", f"{role} added to {member} by {ctx.author}.")

    @role.command(name="remove")
    @commands.guild_only()
    @ctx_admin()
    async def role_remove(self, ctx, member: discord.Member = None, role: discord.Role = None):
        """Remove a role from a member."""
        if not member or not role:
            return await ctx.reply("Usage: `,role remove @user @role`")
        err = self._can_manage_role(ctx, role)
        if err:
            return await ctx.reply(err)
        await member.remove_roles(role, reason=f"Removed by {ctx.author}")
        await ctx.reply(f"Removed {role.mention} from {member.mention}.")

    # ── Reaction roles ────────────────────────────────────────────────────────
    @commands.command(aliases=["rr"])
    @commands.guild_only()
    @commands.has_permissions(manage_roles=True)
    async def reactionrole(self, ctx, action: str = None, message_link: str = None, emoji: str = None, role: discord.Role = None):
        """
        Set up or remove a reaction role.
        Usage:
        `,reactionrole add <message_link> <emoji> @role`
        `,reactionrole remove <message_link> <emoji>`
        """
        if not action or action.lower() not in ("add", "remove") or not message_link or not emoji:
            return await ctx.reply(
                "Usage:\n"
                "• `,reactionrole add <message_link> <emoji> @role`\n"
                "• `,reactionrole remove <message_link> <emoji>`"
            )

        try:
            parts = message_link.strip().rstrip("/").split("/")
            guild_id = int(parts[-3])
            channel_id = int(parts[-2])
            message_id = int(parts[-1])
        except (ValueError, IndexError):
            return await ctx.reply("Invalid message link.")

        if guild_id != ctx.guild.id:
            return await ctx.reply("That message link belongs to another server.")

        if action.lower() == "remove":
            res = await reaction_roles_col.delete_one(
                {"message_id": str(message_id), "emoji": str(emoji), "guild_id": str(ctx.guild.id)}
            )
            if res.deleted_count == 0:
                return await ctx.reply("No reaction role found for that message and emoji.")
            try:
                ch = self.bot.get_channel(channel_id) or await self.bot.fetch_channel(channel_id)
                msg = await ch.fetch_message(message_id)
                await msg.remove_reaction(emoji, ctx.guild.me)
            except discord.HTTPException:
                pass
            return await ctx.reply(f"Removed reaction role for {emoji}.")

        if not role:
            return await ctx.reply("Usage: `,reactionrole add <message_link> <emoji> @role`")

        err = self._can_manage_role(ctx, role)
        if err:
            return await ctx.reply(err)

        try:
            ch = self.bot.get_channel(channel_id) or await self.bot.fetch_channel(channel_id)
            msg = await ch.fetch_message(message_id)
            await msg.add_reaction(emoji)
        except Exception as e:
            return await ctx.reply(f"Error accessing message or emoji: {e}")

        await reaction_roles_col.update_one(
            {"message_id": str(message_id), "emoji": str(emoji)},
            {"$set": {"channel_id": str(channel_id), "guild_id": str(ctx.guild.id), "role_id": str(role.id)}},
            upsert=True
        )
        await ctx.reply(f"Reaction role set: {emoji} → {role.mention}")
    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        if payload.user_id == self.bot.user.id or not payload.guild_id:
            return
        doc = await reaction_roles_col.find_one(
            {"message_id": str(payload.message_id), "emoji": str(payload.emoji)}
        )
        if doc:
            guild = self.bot.get_guild(payload.guild_id)
            if not guild:
                return
            role = guild.get_role(int(doc["role_id"]))
            try:
                member = payload.member or await guild.fetch_member(payload.user_id)
            except discord.HTTPException:
                return
            if role and member and not member.bot:
                try:
                    await member.add_roles(role, reason="Reaction Role")
                except discord.HTTPException:
                    pass

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload: discord.RawReactionActionEvent):
        if not payload.guild_id:
            return
        doc = await reaction_roles_col.find_one(
            {"message_id": str(payload.message_id), "emoji": str(payload.emoji)}
        )
        if doc:
            guild = self.bot.get_guild(payload.guild_id)
            if not guild:
                return
            role = guild.get_role(int(doc["role_id"]))
            try:
                member = await guild.fetch_member(payload.user_id)
            except discord.HTTPException:
                return
            if role and member and not member.bot:
                try:
                    await member.remove_roles(role, reason="Reaction Role removed")
                except discord.HTTPException:
                    pass

    # ── Button roles (Premium) ────────────────────────────────────────────────
    @commands.command(aliases=["br"])
    @commands.guild_only()
    @commands.has_permissions(manage_roles=True)
    @ctx_premium()
    async def buttonrole(self, ctx, *, args: str = None):
        """
        Create a button role panel (Premium).
        Usage: `,buttonrole @role Label | @role2 Label2`
        """
        if not args:
            return await ctx.reply(
                "Usage: `,buttonrole @role Label | @role2 Label2`\n"
                "Example: `,buttonrole @Gamer Gaming | @Artist Art | @Music Music`"
            )

        entries = [e.strip() for e in args.split("|")]
        roles_data = []
        seen_ids = set()

        for entry in entries:
            parts = entry.split()
            if not parts:
                continue
            role_m = parts[0]
            label = " ".join(parts[1:]) or "Role"
            match = re.search(r"\d+", role_m)
            if not match:
                continue
            role = ctx.guild.get_role(int(match.group()))
            if not role or role.id in seen_ids:
                continue

            err = self._can_manage_role(ctx, role)
            if err:
                return await ctx.reply(err)

            seen_ids.add(role.id)
            roles_data.append({"role_id": str(role.id), "label": label[:80]})

        if not roles_data:
            return await ctx.reply("No valid roles found.")
        if len(roles_data) > 25:
            return await ctx.reply("You can only add up to 25 buttons per panel.")

        view = build_button_view(roles_data)
        embed = discord.Embed(
            title="Role Selection",
            description="Click a button to assign or remove a role.",
            color=0x2B2D31
        )
        msg = await ctx.send(embed=embed, view=view)

        await button_roles_col.update_one(
            {"message_id": str(msg.id)},
            {"$set": {"guild_id": str(ctx.guild.id), "channel_id": str(ctx.channel.id), "roles": roles_data}},
            upsert=True
        )
        try:
            await ctx.message.delete()
        except discord.HTTPException:
            pass

    # ── Booster roles ─────────────────────────────────────────────────────────
    @commands.command()
    @commands.guild_only()
    @commands.has_permissions(administrator=True)
    async def boosterrole(self, ctx, role: discord.Role = None):
        """Set a reward role for server boosters."""
        if not role:
            return await ctx.reply("Usage: `,boosterrole @role`")
        err = self._can_manage_role(ctx, role)
        if err:
            return await ctx.reply(err)
        await booster_roles_col.update_one(
            {"guild_id": str(ctx.guild.id)},
            {"$set": {"role_id": str(role.id)}},
            upsert=True
        )
        await ctx.reply(f"Booster reward role set to {role.mention}.")

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        if before.premium_since is None and after.premium_since is not None:
            doc = await booster_roles_col.find_one({"guild_id": str(after.guild.id)})
            if doc:
                role = after.guild.get_role(int(doc["role_id"]))
                if role:
                    try:
                        await after.add_roles(role, reason="Server Boost reward")
                    except discord.HTTPException:
                        pass
        elif before.premium_since is not None and after.premium_since is None:
            doc = await booster_roles_col.find_one({"guild_id": str(after.guild.id)})
            if doc:
                role = after.guild.get_role(int(doc["role_id"]))
                if role and role in after.roles:
                    try:
                        await after.remove_roles(role, reason="Server Boost ended")
                    except discord.HTTPException:
                        pass


async def setup(bot):
    await bot.add_cog(Roles(bot))
