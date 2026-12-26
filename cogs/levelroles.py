import discord
from discord.ext import commands
from discord import app_commands
import asyncio
from datetime import datetime, timezone
from utils.db import db, levels_col
from utils.helpers import BOT_OWNER_ID, ctx_admin, is_premium_server

lr_config_col = db["lr_config"]
lr_extra_col = db["lr_extra"]

EXTRA_ROLES: dict[str, dict] = {
    "Gif": {"perms": {"embed_links": True, "attach_files": True}},
    "React": {"perms": {"add_reactions": True}},
    "Media": {"perms": {"attach_files": True, "embed_links": True}},
    "Ext": {"perms": {"use_external_emojis": True, "use_external_stickers": True}},
    "Speak": {"perms": {"speak": True}},
    "Stream": {"perms": {"stream": True}},
    "Thread": {"perms": {"create_public_threads": True, "send_messages_in_threads": True}},
}

LEVEL_PERM_TIERS: dict[int, dict[str, bool]] = {
    1:  {"read_messages": True, "read_message_history": True, "send_messages": True},
    10: {"add_reactions": True, "embed_links": True},
    20: {"attach_files": True},
    30: {"use_external_emojis": True},
    40: {"use_external_stickers": True, "create_public_threads": True},
    50: {"send_messages_in_threads": True, "stream": True},
    60: {"speak": True},
    70: {"connect": True, "use_voice_activation": True},
    80: {"manage_messages": True},
    90: {"move_members": True},
    100: {"administrator": False},
}


def _level_color(level: int) -> int:
    t = (level - 1) / 99
    r = int(0x36 + (0xF0 - 0x36) * t)
    g = int(0x39 + (0xC0 - 0x39) * t)
    b = int(0x3F + (0x40 - 0x3F) * t)
    return (r << 16) | (g << 8) | b


def _cumulative_perms(level: int) -> discord.Permissions:
    p = discord.Permissions.none()
    for threshold in sorted(LEVEL_PERM_TIERS):
        if level >= threshold:
            for field, val in LEVEL_PERM_TIERS[threshold].items():
                if val:
                    setattr(p, field, True)
    return p


def _cumulative_overwrite(level: int) -> discord.PermissionOverwrite:
    ow = discord.PermissionOverwrite()
    for threshold in sorted(LEVEL_PERM_TIERS):
        if level >= threshold:
            for field, val in LEVEL_PERM_TIERS[threshold].items():
                setattr(ow, field, val)
    return ow


class LevelRoles(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _cfg(self, guild_id: int) -> dict:
        return await lr_config_col.find_one({"guild_id": str(guild_id)}) or {}

    def _get_level_role(self, guild: discord.Guild, cfg: dict, level: int) -> discord.Role | None:
        rid = cfg.get("level_role_ids", {}).get(str(level))
        return guild.get_role(int(rid)) if rid else None

    async def _managed_channels(self, guild: discord.Guild, cfg: dict) -> list:
        ids = cfg.get("managed_ch_ids", [])
        return [guild.get_channel(int(i)) for i in ids if guild.get_channel(int(i))]

    @commands.Cog.listener()
    async def on_guild_remove(self, guild: discord.Guild):
        gid = str(guild.id)
        await lr_config_col.delete_one({"guild_id": gid})
        await lr_extra_col.delete_many({"guild_id": gid})

    async def _apply_member(self, guild: discord.Guild, member: discord.Member, level: int, cfg: dict):
        role_ids = cfg.get("level_role_ids", {})
        managed = await self._managed_channels(guild, cfg)

        target_rid = role_ids.get(str(level))
        target_role = guild.get_role(int(target_rid)) if target_rid else None

        all_roles = [guild.get_role(int(rid)) for rid in role_ids.values() if guild.get_role(int(rid))]
        to_remove = [r for r in all_roles if r in member.roles and r != target_role]
        if to_remove:
            try:
                await member.remove_roles(*to_remove, reason="LevelRoles update")
            except discord.Forbidden:
                pass

        if target_role and target_role not in member.roles:
            try:
                await member.add_roles(target_role, reason=f"Reached level {level}")
            except discord.Forbidden:
                pass

        if managed:
            ow = _cumulative_overwrite(level)
            for ch in managed:
                try:
                    await ch.set_permissions(member, overwrite=ow, reason=f"Level {level} permissions")
                    await asyncio.sleep(0.25)
                except Exception:
                    pass

    @commands.group(name="levelroles", aliases=["lvlroles", "lr"], invoke_without_command=True)
    @commands.guild_only()
    @ctx_admin()
    async def levelroles(self, ctx):
        if not await is_premium_server(ctx.guild.id):
            return await ctx.reply(embed=discord.Embed(
                description="This feature requires **Happy Premium**.",
                color=0x2B2D31
            ))

        cfg = await self._cfg(ctx.guild.id)
        managed = await self._managed_channels(ctx.guild, cfg)
        role_ids = cfg.get("level_role_ids", {})
        extra_ids = cfg.get("extra_role_ids", {})

        embed = discord.Embed(
            title="Level Roles",
            color=0x2B2D31,
            timestamp=datetime.now(timezone.utc)
        )

        active = sum(1 for rid in role_ids.values() if ctx.guild.get_role(int(rid)))
        status = f"**{active}/100** roles active" if active else f"Not set up — run `{ctx.clean_prefix}lr setup`"
        embed.add_field(name="Status", value=status, inline=False)

        extra_lines = []
        for name in EXTRA_ROLES:
            rid = extra_ids.get(name)
            role = ctx.guild.get_role(int(rid)) if rid else None
            extra_lines.append(f"• {role.mention if role else f'`{name}` (missing)'}")
        embed.add_field(name="Extra Roles", value="\n".join(extra_lines), inline=True)

        ch_val = "\n".join(f"• {ch.mention}" for ch in managed[:15]) if managed else f"None — run `{ctx.clean_prefix}lr mc #channel`"
        embed.add_field(name="Managed Channels", value=ch_val, inline=True)

        p = ctx.clean_prefix
        embed.add_field(
            name="Commands",
            value=(
                f"`{p}lr setup` — Create level & extra roles\n"
                f"`{p}lr mc #channel` — Add or remove a managed channel\n"
                f"`{p}lr sync` — Sync roles & permissions for all members\n"
                f"`{p}lr info <1-100>` — View perks for a level\n"
                f"`{p}lr grant @user @role` — Give an extra role\n"
                f"`{p}lr revoke @user @role` — Remove an extra role\n"
                f"`{p}lr grants [@user]` — View active extra roles\n"
                f"`{p}lr teardown` — Delete all level & extra roles"
            ),
            inline=False
        )
        embed.set_footer(text=ctx.guild.name)
        await ctx.reply(embed=embed)

    @levelroles.command(name="setup")
    @commands.guild_only()
    @ctx_admin()
    async def lr_setup(self, ctx):
        if not await is_premium_server(ctx.guild.id):
            return await ctx.reply("This feature requires **Happy Premium**.")

        if not ctx.guild.me.guild_permissions.manage_roles:
            return await ctx.reply("I need the **Manage Roles** permission first.")

        msg = await ctx.reply(embed=discord.Embed(
            description="Creating 100 level roles and extra roles. This takes about 2 minutes...",
            color=0x2B2D31
        ))

        cfg = await self._cfg(ctx.guild.id)
        level_role_ids: dict[str, str] = dict(cfg.get("level_role_ids", {}))
        extra_role_ids: dict[str, str] = dict(cfg.get("extra_role_ids", {}))

        for level in range(1, 101):
            rid = level_role_ids.get(str(level))
            if rid and ctx.guild.get_role(int(rid)):
                continue

            role_name = f"Lvl {level}"
            existing = discord.utils.get(ctx.guild.roles, name=role_name)
            if existing:
                level_role_ids[str(level)] = str(existing.id)
            else:
                try:
                    new_role = await ctx.guild.create_role(
                        name=role_name,
                        permissions=_cumulative_perms(level),
                        color=discord.Color(_level_color(level)),
                        reason="LevelRoles setup"
                    )
                    level_role_ids[str(level)] = str(new_role.id)
                except discord.Forbidden:
                    return await msg.edit(embed=discord.Embed(
                        description="Missing permissions to create roles.",
                        color=0x2B2D31
                    ))
                except discord.HTTPException:
                    pass

            await asyncio.sleep(0.35)
            if level % 25 == 0:
                await msg.edit(embed=discord.Embed(
                    description=f"Creating roles... **{level}/100** done.",
                    color=0x2B2D31
                ))

        for name, data in EXTRA_ROLES.items():
            rid = extra_role_ids.get(name)
            if rid and ctx.guild.get_role(int(rid)):
                continue

            existing = discord.utils.get(ctx.guild.roles, name=name)
            if existing:
                extra_role_ids[name] = str(existing.id)
            else:
                try:
                    new_role = await ctx.guild.create_role(
                        name=name,
                        permissions=discord.Permissions(**data["perms"]),
                        color=discord.Color(0x2B2D31),
                        reason=f"LevelRoles extra role: {name}"
                    )
                    extra_role_ids[name] = str(new_role.id)
                except (discord.Forbidden, discord.HTTPException):
                    pass
            await asyncio.sleep(0.4)

        await lr_config_col.update_one(
            {"guild_id": str(ctx.guild.id)},
            {"$set": {
                "guild_id": str(ctx.guild.id),
                "level_role_ids": level_role_ids,
                "extra_role_ids": extra_role_ids,
                "managed_ch_ids": cfg.get("managed_ch_ids", []),
            }},
            upsert=True
        )

        done_embed = discord.Embed(
            title="Setup Complete",
            description=(
                f"Created **100** level roles and **{len(EXTRA_ROLES)}** extra roles.\n\n"
                f"• Use `{ctx.clean_prefix}lr mc #channel` to add managed channels\n"
                f"• Use `{ctx.clean_prefix}lr sync` to update existing members"
            ),
            color=0x2B2D31
        )
        await msg.edit(embed=done_embed)

    @levelroles.command(name="managechannel", aliases=["mc"])
    @commands.guild_only()
    @ctx_admin()
    async def lr_managechannel(self, ctx, channel: discord.abc.GuildChannel = None):
        if not await is_premium_server(ctx.guild.id):
            return await ctx.reply("This feature requires **Happy Premium**.")

        cfg = await self._cfg(ctx.guild.id)
        if not channel:
            managed = await self._managed_channels(ctx.guild, cfg)
            if not managed:
                return await ctx.reply(f"No managed channels set. Usage: `{ctx.clean_prefix}lr mc #channel`")
            return await ctx.reply(embed=discord.Embed(
                title="Managed Channels",
                description="\n".join(f"• {ch.mention}" for ch in managed),
                color=0x2B2D31
            ))

        ids = list(cfg.get("managed_ch_ids", []))
        cid = str(channel.id)
        if cid in ids:
            ids.remove(cid)
            action = "Removed"
        else:
            ids.append(cid)
            action = "Added"

        await lr_config_col.update_one(
            {"guild_id": str(ctx.guild.id)},
            {"$set": {"managed_ch_ids": ids}},
            upsert=True
        )
        await ctx.reply(embed=discord.Embed(
            description=f"{action} {channel.mention}. Run `{ctx.clean_prefix}lr sync` to apply changes.",
            color=0x2B2D31
        ))

    @levelroles.command(name="info")
    @commands.guild_only()
    async def lr_info(self, ctx, level: int = None):
        if level is None or not 1 <= level <= 100:
            return await ctx.reply(f"Pick a level between 1 and 100. Usage: `{ctx.clean_prefix}lr info <1-100>`")

        cfg = await self._cfg(ctx.guild.id)
        role = self._get_level_role(ctx.guild, cfg, level)

        all_perms: dict[str, bool] = {}
        for t, p in LEVEL_PERM_TIERS.items():
            if level >= t:
                all_perms.update(p)
        granted = [k for k, v in all_perms.items() if v]

        count = await levels_col.count_documents({"guild_id": str(ctx.guild.id), "level": level})

        embed = discord.Embed(title=f"Level {level}", color=discord.Color(_level_color(level)))
        embed.add_field(name="Role", value=role.mention if role else "Not created", inline=True)
        embed.add_field(name="Members", value=f"{count}", inline=True)
        embed.add_field(
            name="Permissions",
            value=", ".join(f"`{p}`" for p in granted) if granted else "`None`",
            inline=False
        )
        await ctx.reply(embed=embed)

    @levelroles.command(name="sync")
    @commands.guild_only()
    @ctx_admin()
    async def lr_sync(self, ctx):
        if not await is_premium_server(ctx.guild.id):
            return await ctx.reply("This feature requires **Happy Premium**.")

        cfg = await self._cfg(ctx.guild.id)
        if not cfg.get("level_role_ids"):
            return await ctx.reply(f"Run `{ctx.clean_prefix}lr setup` first.")

        msg = await ctx.reply(embed=discord.Embed(
            description="Syncing member roles and channel permissions...",
            color=0x2B2D31
        ))

        xp_docs = await levels_col.find({"guild_id": str(ctx.guild.id)}).to_list(None)
        done = 0
        for i, doc in enumerate(xp_docs):
            member = ctx.guild.get_member(int(doc["user_id"]))
            level = doc.get("level", 0)
            if not member or level < 1:
                continue
            try:
                await self._apply_member(ctx.guild, member, level, cfg)
                done += 1
            except Exception:
                pass

            if (i + 1) % 25 == 0:
                await msg.edit(embed=discord.Embed(
                    description=f"Syncing... **{i + 1}/{len(xp_docs)}** checked.",
                    color=0x2B2D31
                ))

        await msg.edit(embed=discord.Embed(
            description=f"Synced **{done}** members.",
            color=0x2B2D31
        ))

    @levelroles.command(name="grant")
    @commands.guild_only()
    @ctx_admin()
    async def lr_grant(self, ctx, member: discord.Member = None, role: discord.Role = None):
        if not await is_premium_server(ctx.guild.id):
            return await ctx.reply("This feature requires **Happy Premium**.")

        if not member or not role:
            return await ctx.reply(f"Usage: `{ctx.clean_prefix}lr grant @user @role`")

        if ctx.guild.me.top_role <= role:
            return await ctx.reply("That role is higher than my top role.")

        if ctx.author.id != BOT_OWNER_ID and ctx.author.top_role <= role:
            return await ctx.reply("That role is higher than your top role.")

        if role not in member.roles:
            await member.add_roles(role, reason="LevelRoles grant")

        await lr_extra_col.update_one(
            {"guild_id": str(ctx.guild.id), "user_id": str(member.id)},
            {"$addToSet": {"role_ids": str(role.id)}},
            upsert=True
        )
        await ctx.reply(embed=discord.Embed(
            description=f"Granted {role.mention} to {member.mention}.",
            color=0x2B2D31
        ))

    @levelroles.command(name="revoke")
    @commands.guild_only()
    @ctx_admin()
    async def lr_revoke(self, ctx, member: discord.Member = None, role: discord.Role = None):
        if not await is_premium_server(ctx.guild.id):
            return await ctx.reply("This feature requires **Happy Premium**.")

        if not member or not role:
            return await ctx.reply(f"Usage: `{ctx.clean_prefix}lr revoke @user @role`")

        if role in member.roles:
            await member.remove_roles(role, reason="LevelRoles revoke")

        await lr_extra_col.update_one(
            {"guild_id": str(ctx.guild.id), "user_id": str(member.id)},
            {"$pull": {"role_ids": str(role.id)}}
        )
        await ctx.reply(embed=discord.Embed(
            description=f"Revoked {role.mention} from {member.mention}.",
            color=0x2B2D31
        ))

    @levelroles.command(name="grants")
    @commands.guild_only()
    async def lr_grants(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        doc = await lr_extra_col.find_one({"guild_id": str(ctx.guild.id), "user_id": str(member.id)})

        if not doc or not doc.get("role_ids"):
            return await ctx.reply(embed=discord.Embed(
                description=f"{member.mention} has no extra roles.",
                color=0x2B2D31
            ))

        lines = []
        for rid in doc["role_ids"]:
            role = ctx.guild.get_role(int(rid))
            lines.append(f"• {role.mention if role else f'`Deleted ({rid})`'}")

        await ctx.reply(embed=discord.Embed(
            title=f"{member.display_name}'s Extra Roles",
            description="\n".join(lines),
            color=0x2B2D31
        ))

    @levelroles.command(name="teardown")
    @commands.guild_only()
    @ctx_admin()
    async def lr_teardown(self, ctx):
        if not await is_premium_server(ctx.guild.id):
            return await ctx.reply("This feature requires **Happy Premium**.")

        await ctx.reply(embed=discord.Embed(
            title="Confirm Teardown",
            description="This will delete all 100 level roles and extra roles.\nType `confirm teardown` within 30s to continue.",
            color=0x2B2D31
        ))

        try:
            reply = await self.bot.wait_for(
                "message",
                check=lambda m: m.author == ctx.author and m.channel == ctx.channel,
                timeout=30
            )
        except asyncio.TimeoutError:
            return await ctx.send("Teardown cancelled (timed out).")

        if reply.content.strip().lower() != "confirm teardown":
            return await ctx.send("Teardown cancelled.")

        cfg = await self._cfg(ctx.guild.id)
        msg = await ctx.send(embed=discord.Embed(description="Deleting roles...", color=0x2B2D31))

        deleted = 0
        all_rids = list(cfg.get("level_role_ids", {}).values()) + list(cfg.get("extra_role_ids", {}).values())
        for rid in all_rids:
            role = ctx.guild.get_role(int(rid))
            if role:
                try:
                    await role.delete(reason="LevelRoles teardown")
                    deleted += 1
                except Exception:
                    pass
                await asyncio.sleep(0.35)

        await lr_config_col.delete_one({"guild_id": str(ctx.guild.id)})
        await lr_extra_col.delete_many({"guild_id": str(ctx.guild.id)})

        await msg.edit(embed=discord.Embed(
            description=f"Teardown complete. Deleted **{deleted}** roles.",
            color=0x2B2D31
        ))

    async def on_level_up(self, guild: discord.Guild, member: discord.Member, new_level: int):
        if not await is_premium_server(guild.id):
            return
        cfg = await self._cfg(guild.id)
        if not cfg.get("level_role_ids"):
            return
        await self._apply_member(guild, member, new_level, cfg)

    @app_commands.command(name="levelroles", description="View the level role system status")
    @app_commands.guild_only()
    async def slash_levelroles(self, interaction: discord.Interaction):
        if not await is_premium_server(interaction.guild.id):
            return await interaction.response.send_message("This feature requires **Happy Premium**.", ephemeral=True)

        cfg = await self._cfg(interaction.guild.id)
        role_ids = cfg.get("level_role_ids", {})
        total = sum(1 for rid in role_ids.values() if interaction.guild.get_role(int(rid)))

        embed = discord.Embed(title="Level Roles", color=0x2B2D31)
        embed.add_field(name="Status", value=f"**{total}/100** roles active", inline=True)
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot):
    await bot.add_cog(LevelRoles(bot))
