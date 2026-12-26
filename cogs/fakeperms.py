import discord
from discord.ext import commands

from utils.db import fake_perms_col as fake_col
from utils import secui

ALLOWED = {
    "ban_members": "Ban",
    "kick_members": "Kick",
    "moderate_members": "Timeout",
    "manage_messages": "Delete messages",
    "manage_nicknames": "Change nicknames",
    "manage_channels": "Lock channels",
    "view_audit_log": "View audit log",
}

ALIASES = {
    "ban": "ban_members",
    "kick": "kick_members",
    "timeout": "moderate_members",
    "mute": "moderate_members",
    "messages": "manage_messages",
    "purge": "manage_messages",
    "delete": "manage_messages",
    "nick": "manage_nicknames",
    "nicknames": "manage_nicknames",
    "channels": "manage_channels",
    "lock": "manage_channels",
    "audit": "view_audit_log",
}

_fake = {}


def resolve(name):
    key = (name or "").lower().strip().replace(" ", "_")
    key = ALIASES.get(key, key)
    return key if key in ALLOWED else None


class FakeContext(commands.Context):
    @property
    def has_fake_perms(self):
        if self.guild is None:
            return False
        roles = _fake.get(self.guild.id)
        if not roles:
            return False
        return any(roles.get(r.id) for r in getattr(self.author, "roles", []))

    @property
    def permissions(self):
        base = commands.Context.permissions.function(self)
        if self.guild is None:
            return base

        roles = _fake.get(self.guild.id)
        if not roles:
            return base
        merged = discord.Permissions(base.value)
        for role in getattr(self.author, "roles", []):
            for name in roles.get(role.id, ()):
                setattr(merged, name, True)
        return merged


class FakePerms(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._original = None

    async def cog_load(self):
        await self._reload()
        self._original = self.bot.get_context

        async def get_context(origin, *, cls=commands.Context):
            use = FakeContext if cls is commands.Context else cls
            return await self._original(origin, cls=use)

        self.bot.get_context = get_context

    def cog_unload(self):
        if self._original is not None:
            self.bot.get_context = self._original
        _fake.clear()

    async def _reload(self):
        _fake.clear()
        async for doc in fake_col.find({}):
            valid = {p for p in doc.get("perms", []) if p in ALLOWED}
            if valid:
                _fake.setdefault(int(doc["guild_id"]), {})[int(doc["role_id"])] = valid

    async def _store(self, guild_id, role_id, perms):
        gid, rid = str(guild_id), str(role_id)
        if perms:
            await fake_col.update_one(
                {"guild_id": gid, "role_id": rid},
                {"$set": {"perms": sorted(perms)}},
                upsert=True,
            )
            _fake.setdefault(guild_id, {})[role_id] = set(perms)
        else:
            await fake_col.delete_one({"guild_id": gid, "role_id": rid})
            _fake.get(guild_id, {}).pop(role_id, None)

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role):
        await self._store(role.guild.id, role.id, set())

    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        await fake_col.delete_many({"guild_id": str(guild.id)})
        _fake.pop(guild.id, None)

    @commands.group(name="fakeperms", aliases=["fp", "fakepermissions"], invoke_without_command=True)
    @commands.guild_only()
    @secui.trusted_only()
    async def fakeperms(self, ctx):
        roles = _fake.get(ctx.guild.id, {})
        lines = []
        for rid, perms in roles.items():
            role = ctx.guild.get_role(rid)
            if role and perms:
                names = "  ·  ".join(ALLOWED[p] for p in sorted(perms))
                lines.append(f"{role.mention}\n{names}")

        embed = secui.make(
            "🎭  Fake Permissions",
            "Lets a role use the bot's moderation commands without giving it real Discord permissions. "
            "Your moderators can help, and nobody gets dangerous power.",
            secui.NEUTRAL,
        )
        embed.add_field(name="Roles with fake permissions", value="\n\n".join(lines) or "None yet", inline=False)
        embed.add_field(
            name="What you can give",
            value="  ·  ".join(f"`{k}`" for k in ("ban", "kick", "timeout", "messages", "nicknames", "channels", "audit")),
            inline=False,
        )
        embed.add_field(
            name="Commands",
            value=(
                f"`{ctx.clean_prefix}fakeperms grant @role <permission...>`\n"
                f"`{ctx.clean_prefix}fakeperms revoke @role <permission...>`\n"
                f"`{ctx.clean_prefix}fakeperms check [@member]`\n"
                f"`{ctx.clean_prefix}fakeperms reset @role`"
            ),
            inline=False,
        )
        embed.set_footer(text="Admin, Manage Server and Manage Roles can never be given this way")
        await secui.send(ctx, embed)

    @fakeperms.command(name="grant", aliases=["add"])
    @commands.guild_only()
    @secui.trusted_only()
    async def fp_grant(self, ctx, role: discord.Role = None, *permissions: str):
        if role is None or not permissions:
            return await secui.send(
                ctx,
                secui.fail(
                    f"Use `{ctx.clean_prefix}fakeperms grant @role ban kick`.\n"
                    "Options: ban, kick, timeout, messages, nicknames, channels, audit"
                ),
            )
        if role.is_default():
            return await secui.send(ctx, secui.fail("You cannot use the everyone role. Pick a staff role."))

        perms = set(_fake.get(ctx.guild.id, {}).get(role.id, set()))
        added, already, invalid = [], [], []

        for p in permissions:
            name = resolve(p)
            if name is None:
                invalid.append(p)
            elif name in perms:
                already.append(ALLOWED[name])
            else:
                perms.add(name)
                added.append(ALLOWED[name])

        if not added:
            if already and not invalid:
                return await secui.send(
                    ctx, secui.fail(f"{role.mention} already has **{', '.join(already)}**.")
                )
            return await secui.send(
                ctx,
                secui.fail(
                    "No valid new permissions given.\n"
                    "Options: ban, kick, timeout, messages, nicknames, channels, audit"
                ),
            )

        await self._store(ctx.guild.id, role.id, perms)
        msg = f"{role.mention} can now use **{', '.join(added)}** commands."
        if already:
            msg += f"\nAlready had: **{', '.join(already)}**"
        if invalid:
            msg += f"\nIgnored unknown: `{', '.join(invalid)}`"
        await secui.send(ctx, secui.ok(msg))

    @fakeperms.command(name="revoke", aliases=["remove"])
    @commands.guild_only()
    @secui.trusted_only()
    async def fp_revoke(self, ctx, role: discord.Role = None, *permissions: str):
        if role is None or not permissions:
            return await secui.send(
                ctx,
                secui.fail(f"Use `{ctx.clean_prefix}fakeperms revoke @role ban kick`."),
            )

        perms = set(_fake.get(ctx.guild.id, {}).get(role.id, set()))
        removed, missing, invalid = [], [], []

        for p in permissions:
            name = resolve(p)
            if name is None:
                invalid.append(p)
            elif name not in perms:
                missing.append(ALLOWED[name])
            else:
                perms.discard(name)
                removed.append(ALLOWED[name])

        if not removed:
            if missing and not invalid:
                return await secui.send(
                    ctx, secui.fail(f"{role.mention} does not have **{', '.join(missing)}**.")
                )
            return await secui.send(ctx, secui.fail("No matching fake permissions found to remove."))

        await self._store(ctx.guild.id, role.id, perms)
        msg = f"{role.mention} can no longer use **{', '.join(removed)}** commands."
        if missing:
            msg += f"\nDidn't have: **{', '.join(missing)}**"
        if invalid:
            msg += f"\nIgnored unknown: `{', '.join(invalid)}`"
        await secui.send(ctx, secui.ok(msg))

    @fakeperms.command(name="check", aliases=["info", "who"])
    @commands.guild_only()
    @secui.trusted_only()
    async def fp_check(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        roles = _fake.get(ctx.guild.id, {})
        found = set()
        granting_roles = []

        for role in member.roles:
            r_perms = roles.get(role.id)
            if r_perms:
                found.update(r_perms)
                granting_roles.append(role.mention)

        if not found:
            return await secui.send(
                ctx, secui.fail(f"{member.mention} has no fake permissions from any of their roles.")
            )

        names = "  ·  ".join(ALLOWED[p] for p in sorted(found))
        embed = secui.make(
            f"🎭  {member.display_name}'s Fake Permissions",
            f"**Permissions:** {names}\n**From roles:** {', '.join(granting_roles)}",
            secui.NEUTRAL,
        )
        await secui.send(ctx, embed)

    @fakeperms.command(name="reset", aliases=["clear"])
    @commands.guild_only()
    @secui.trusted_only()
    async def fp_reset(self, ctx, role: discord.Role = None):
        if role is None:
            return await secui.send(ctx, secui.fail(f"Use `{ctx.clean_prefix}fakeperms reset @role`."))
        if not _fake.get(ctx.guild.id, {}).get(role.id):
            return await secui.send(ctx, secui.fail(f"{role.mention} has no fake permissions to clear."))
        await self._store(ctx.guild.id, role.id, set())
        await secui.send(ctx, secui.ok(f"All fake permissions removed from {role.mention}."))


async def setup(bot):
    await bot.add_cog(FakePerms(bot))
