const T = { S: "Server", U: "You", A: "Premium", B: "You + server" };

const CATS = {
    fun: "Fun",
    roleplay: "Roleplay",
    utility: "Utility",
    profile: "Profile",
    levels: "Levels",
    economy: "Economy",
    games: "Games",
    tracker: "Tracker",
    mod: "Moderation",
    roles: "Roles",
    tickets: "Tickets",
    setup: "Server Setup",
    admin: "Admin",
    emojis: "Custom Emojis",
    ai: "AI Chat",
    automod: "Auto-Mod",
    antinuke: "Anti-Nuke",
    antiraid: "Anti-Raid",
    fakeperms: "Fake Perms",
    premium: "Premium",
    studio: "Server Studio",
    extraperm: "Extra Perms",
    levelroles: "Level Roles",
    owner: "Owner"
};

const D = {
    fun: [
        ["ship @user1 @user2", "See how well two people match"],
        ["hot [@user]", "See how hot someone is"],
        ["8ball <question>", "Ask the magic 8-ball"],
        ["dice [sides]", "Roll a dice"],
        ["wouldyourather", "A fun question with vote buttons"],
        ["roast / praise [@user]", "A friendly roast or a nice compliment"],
        ["shrug [text]", "Send a shrug"]
    ],
    roleplay: [
        ["hug / pat / slap / kiss / poke / highfive [@user]", "Fun actions with another member"],
        ["bonk / cuddle / boop / wave / stare [@user]", "More fun actions"]
    ],
    utility: [
        ["ping", "See how fast the bot replies"],
        ["userinfo / avatar [@user]", "See a member's details or picture"],
        ["serverinfo / servercard", "See details about this server"],
        ["membercount", "See how many people and bots are here"],
        ["translate <lang> <text>", "Turn text into another language"],
        ["urban <word>", "Look up a word on Urban Dictionary"],
        ["afk [reason]", "Go away. The bot tells people who ping you"],
        ["mimic @user <message>", "Send a message that looks like it is from a member", "mod"],
        ["echo [#channel] <message>", "Make the bot send a message", "mod"]
    ],
    profile: [
        ["profile [@user]", "See a profile card"],
        ["profile bio / location / clear", "Edit your profile"],
        ["birthday [@user]", "See someone's birthday"],
        ["birthday set DD/MM", "Set your birthday. The bot wishes you"],
        ["birthday list / remove", "See upcoming birthdays or delete yours"],
        ["birthday channel #channel", "Choose where birthday wishes go", "admin"]
    ],
    levels: [
        ["level [@user]", "See your level and progress"],
        ["leaderboard", "See the top 10 active members"],
        ["setlevel @user <n>", "Set a member's level", "admin"],
        ["resetxp [@user]", "Reset points", "admin"],
        ["togglelevels on/off", "Turn level-up messages on or off", "admin"]
    ],
    economy: [
        ["balance / daily / work", "See your HC, collect daily HC, earn HC"],
        ["deposit / withdraw <amount>", "Move HC between wallet and bank"],
        ["transfer @user <amount>", "Send HC to someone"],
        ["shop / buy / inventory / use / gift", "Buy, keep, use and give items"],
        ["loan take / pay", "Borrow HC and pay it back"],
        ["coinflip / slots / rob", "Bet or steal HC. You can lose"],
        ["trade offer / accept / decline / cancel / list", "Trade with other members"],
        ["invest in / check / collect / withdraw", "Grow your HC over time"],
        ["richlist", "See the 10 richest people"],
        ["givecash / takecash / resetcash", "Change a user's HC", "owner"]
    ],
    games: [
        ["guessword / gw", "Guess the Word with friends"],
        ["guess / guesstime <seconds> / endgame", "Guess the Number games"],
        ["wordchain / wc", "Each word starts with the last letter of the one before"],
        ["mafia / ma", "Play Mafia with extra roles"],
        ["guessagent / gta", "Describe your word, talk and vote"],
        ["finalnight / fn", "Assassins hunt civilians in shared rooms"],
        ["stats", "See server and global game stats"],
        ["counting setup / reset", "Set up or restart the counting channel", "mod"],
        ["counting stats", "See the best count so far"]
    ],
    tracker: [
        ["invites [@user]", "See how many people someone invited"],
        ["inviteleaderboard / inviteinfo <code>", "See top inviters or an invite's details"],
        ["invitelog #channel / invitelogdisable", "Choose or stop invite logs", "admin"],
        ["invitereset [@user]", "Reset invite counts", "admin"],
        ["messages / msgleaderboard / msgstats", "See message counts"],
        ["msgreset [@user]", "Reset message counts", "admin"]
    ],
    mod: [
        ["kick / ban <@user/id> [reason]", "Remove or ban a member", "mod"],
        ["massban <id> <id> ...", "Ban up to 50 people at once", "mod"],
        ["tempban <@user/id> <time>", "Ban for a set time like 30m, 2h or 7d", "mod"],
        ["unban <user_id>", "Unban someone using their ID", "mod"],
        ["mute / unmute <@user/id> [time]", "Stop or allow chatting. Up to 28 days", "mod"],
        ["softban <@user/id>", "Ban then unban to wipe recent messages", "mod"],
        ["warn / warnings / clearwarns", "Give, see or clear warnings", "mod"],
        ["nickname <@user/id> [name]", "Change or reset a nickname", "mod"],
        ["note / cases / case", "Private notes and past actions", "mod"],
        ["purge <amount>", "Delete recent messages. Filters: bots, links, images, @user", "mod"],
        ["lock / unlock [#channel]", "Stop or allow chatting in a channel", "mod"],
        ["vclock / vcunlock [#vc]", "Lock or unlock a voice channel", "mod"],
        ["lockdown / unlockdown", "Lock every channel in an emergency", "admin"],
        ["jail / unjail <@user/id>", "Send a member to jail and free them", "mod"],
        ["sticky / unsticky", "Keep a message at the bottom of a channel", "mod"],
        ["slowmode <seconds> [#ch]", "Set a wait time between messages", "mod"],
        ["topic / rename", "Change the channel topic or name", "mod"]
    ],
    roles: [
        ["role add / remove @user @role", "Give or take a role", "admin"],
        ["massrole add / remove", "Change roles for everyone or all bots", "admin"],
        ["reactionrole add", "Give a role when people react", "admin"],
        ["buttonrole @role Label | ...", "A panel where buttons give roles", "admin", "A"],
        ["boosterrole @role", "A reward role for boosters", "admin"]
    ],
    tickets: [
        ["ticket setup / staffrole", "Set up tickets and who can see them", "admin"],
        ["ticket close / add / remove", "Manage one ticket", "mod"]
    ],
    setup: [
        ["quicksetup", "Create basic channels and roles for you", "admin"],
        ["jailsetup / setupmute", "Create the jail and mute roles", "admin"],
        ["welcome set / message / gif / test", "Set up welcome messages", "admin"],
        ["bye set / message / gif / test", "Set up goodbye messages", "admin"],
        ["boost set / message / test", "Thank people who boost", "admin"],
        ["joindm message / test", "A private message for new members", "admin"],
        ["poj start / stop / list", "Ping new members, then delete the ping", "admin"],
        ["variables", "See the words you can use in messages", "admin"],
        ["logs set / disable", "Choose where logs go", "admin"],
        ["counter create <type> #vc", "Show a live count in a voice channel", "admin"]
    ],
    admin: [
        ["settings", "See all server settings", "admin"],
        ["prefix", "See the command symbol"],
        ["prefix set / remove", "Change the command symbol", "admin"],
        ["prefix self / selfremove", "Pick your own symbol", "everyone", "A"],
        ["premiumrole @role", "Choose a role for premium members", "admin"],
        ["disable / enable <command>", "Turn a command off or on", "admin"],
        ["announce [#ch] <message>", "Post an announcement", "mod"],
        ["giveaway <time> <winners> <prize>", "Start a giveaway", "mod"],
        ["giveaway end / reroll <id>", "End a giveaway or pick new winners", "mod"],
        ["embed create / send", "Build and send a custom message card", "admin"],
        ["togglereactions on/off", "Turn automatic heart reactions on or off", "admin"]
    ],
    emojis: [
        ["emoji steal", "Add emojis or a sticker from a message", "admin"],
        ["emoji rename / remove / list", "Manage your server emojis", "admin"],
        ["Apps ▸ Steal Emojis & Stickers", "Press and hold a message, choose Apps"],
        ["/sendemoji <text>", "Use any emoji, even without Nitro"],
        ["/emojisearch <name>", "Find emojis from your other servers", "admin"]
    ],
    ai: [
        ["@Happy <message>", "Chat with me. Mention me or reply to me", "everyone", "B"],
        ["aiserver on/off", "Turn AI chat on or off here", "admin"],
        ["aichannel add / remove #channel", "Pick up to 5 channels where I chat", "admin"],
        ["aichannel reset", "Go back to channels named happy, bot or commands", "admin"]
    ],
    automod: [
        ["automod", "Open the Auto-Mod panel", "admin"],
        ["automod enable / disable / logs / punishment / limit", "Turn it on and tune it", "admin"],
        ["automod ignore #channel / @role", "Skip a channel or role", "admin"],
        ["automod words add / remove / clear", "Manage blocked words", "admin"],
        ["automod phishing block / unblock / safe / unsafe / action", "Manage scam link protection", "admin"]
    ],
    antinuke: [
        ["antinuke enable / disable", "Turn Anti-Nuke on or off", "trusted"],
        ["antinuke whitelist add / remove @member", "Trust or stop trusting someone", "trusted"],
        ["antinuke punishment / logs / limit", "Choose the action, alerts and limits", "trusted"],
        ["antinuke bots allow / deny <bot id>", "Approve or block a bot", "trusted"]
    ],
    antiraid: [
        ["antiraid enable / disable", "Turn Anti-Raid on or off", "trusted"],
        ["antiraid action / limit / age / duration / logs", "Tune how raids are handled", "trusted"],
        ["antiraid start / stop", "Start or end raid mode now", "trusted"]
    ],
    fakeperms: [
        ["fakeperms", "See roles with fake permissions", "trusted"],
        ["fakeperms grant / revoke / reset @role", "Change fake permissions", "trusted"]
    ],
    premium: [
        ["perks", "See your Premium status"],
        ["badge [on/off]", "Show or hide your badge", "everyone", "U"],
        ["color [name]", "Pick a color role for your name", "everyone", "S"],
        ["/catch <link>", "Save a message as a picture in your DMs. Costs HC, half price with Premium"],

        ["Apps ▸ Catch", "Press and hold a message, choose Apps, then Catch"],
        ["call", "Talk live with another server", "admin", "S"],
        ["callinfo", "See your call status"],
        ["hangup", "End the call or leave the line", "admin"],
        ["vcsetup create / limit / name / remove", "Private voice rooms", "admin", "S"],
        ["bumpreminder on/off / bumppingrole @role", "Remind your server after a DISBOARD bump", "admin", "S"],
        ["setstatus  / remove", "Add your own text to the bot's status", "admin", "S"]
    ],
    studio: [
        ["studio", "See all Server Studio settings", "admin"],
        ["studio channel #channel ", "Set a channel to media, chat, links or embeds", "admin", "S"],
        ["studio autoreact add / remove", "React to messages in a channel", "admin", "S"],
        ["studio autopin / autorole / milestone", "Auto pin, new member role and milestones", "admin", "S"],
        ["studio badge on / off / symbol / sync", "Badge before Premium members' names", "admin"],
        ["studio colors / setup / add / remove", "Color roles for members", "admin", "S"],
        ["glowup", "Make your server look nice in one click", "admin", "S"]
    ],
    extraperm: [
        ["extraperm setup / teardown", "Create or delete the extra permission roles", "admin", "A"],
        ["extraperm give / take @member ", "Give or take an extra role", "admin", "A"],
        ["extraperm list / info", "See roles and what they allow", "everyone", "A"]
    ],
    levelroles: [
        ["levelroles setup / sync / teardown", "Create, fix or delete level roles", "admin", "A"],
        ["levelroles managechannel #ch", "Choose channels handled for you", "admin", "A"],
        ["levelroles grant / revoke @member @role", "Give or take an extra role", "admin", "A"],
        ["levelroles info  / grants", "See what a level gives", "everyone", "A"]
    ],
    owner: [
        ["premium add / remove / info", "Manage who has Premium", "owner"],
        ["aimode on/off / aiblock ", "Control AI chat everywhere", "owner"],
        ["maintenance on/off", "Turn maintenance mode on or off", "owner"],
        ["botstatus set / set24h / reset", "Set the bot's status", "owner"],
        ["serverlist / leaveguild / dm / broadcast", "Server and message tools", "owner"],
        ["blacklist add / remove", "Block a user or server", "owner"],
        ["sync / reload / load / unload / cogs", "Update the bot without restarting", "owner"],
        ["setavatar / setbanner / setbotname", "Change how the bot looks", "owner"],
        ["botinfo / shutdown", "See bot details or turn it off", "owner"]
    ]
};
const ROWS = [];
for (const c in D) {
    for (const r of D[c]) {
        ROWS.push({ c: c, cmd: r[0], d: r[1], p: r[2] || "everyone", t: r[3] || "" });
    }
}
const PL = { everyone: "Everyone", mod: "Moderator", admin: "Admin", trusted: "Trusted", owner: "Owner" };
const $ = id => document.getElementById(id);

function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
}

function shown(cmd) {
    return /^(\/|Apps |@)/.test(cmd) ? cmd : "," + cmd;
}

$("n-cmd").textContent = ROWS.length;
$("n-cat").textContent = Object.keys(CATS).length;
$("n-prem").textContent = ROWS.filter(r => r.t).length;
const sel = $("cat");
sel.append(new Option("All topics", "all"));
for (const k in CATS) sel.append(new Option(CATS[k], k));

function render() {
    const q = $("q").value.trim().toLowerCase().slice(0, 40);
    const perm = $("perm").value;
    const cat = sel.value;
    const prem = $("prem").checked;
    const out = ROWS.filter(r =>
        (perm === "all" || r.p === perm) &&
        (cat === "all" || r.c === cat) &&
        (!prem || r.t) &&
        (!q || (r.cmd + " " + r.d + " " + CATS[r.c]).toLowerCase().includes(q))
    );
    const body = $("rows");
    body.replaceChildren();
    if (!out.length) {
        const tr = el("tr");
        const td = el("td", "empty", "Nothing found. Try another word.");
        td.colSpan = 4;
        tr.append(td);
        body.append(tr);
    }
    for (const r of out) {
        const tr = el("tr");
        const first = el("td", null, shown(r.cmd));
        if (r.t) first.append(el("span", "tag prem", T[r.t] || "Premium"));
        const who = el("td");
        who.append(el("span", "tag " + r.p, PL[r.p] || "Everyone"));
        tr.append(first, el("td", null, r.d), who, el("td", "t", CATS[r.c]));
        body.append(tr);
    }
    $("count").textContent = out.length + " of " + ROWS.length + " commands";
}
for (const id of["q", "perm", "cat", "prem"]) {
    $(id).addEventListener(id === "q" ? "input" : "change", render);
}
render();
const tabs = document.querySelectorAll("nav button");
for (const b of tabs) {
    b.addEventListener("click", () => {
        for (const o of tabs) {
            const on = o === b;
            o.setAttribute("aria-selected", on);
            $(o.dataset.tab).hidden = !on;
        }
    });
}