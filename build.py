"""Builds the animated SVG cards for the GitHub profile README. Standard library only.

    python build.py            stars come from the GitHub API
    python build.py --offline  keep the star counts saved in stars.json
"""
import json, os, random, sys, urllib.request
from html import escape
from pathlib import Path

USER = "mishgoldenberg"
ROOT = Path(__file__).parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Inter,Roboto,Helvetica,Arial,sans-serif"
MONO = "Consolas,'SF Mono',Menlo,'DejaVu Sans Mono',monospace"
# GitHub dark theme: canvas, border, raised fill, text, muted text, link
INK, LINE, CHIP, TEXT, MUTED, LINK = "#0d1117", "#3d444d", "#212830", "#f0f6fc", "#9198a1", "#4493f8"
PANEL = INK
INDIGO, GREEN, RED, AMBER = "#4f46e5", "#3fb950", "#f43f5e", "#fbbf24"
LANG = {"TypeScript": "#3178c6", "Python": "#3572A5", "HCL": "#844FBA", "PowerShell": "#5b8fd9"}


def stars():
    cache = ROOT / "stars.json"
    if "--offline" in sys.argv:
        return json.loads(cache.read_text())
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100",
                                 headers={"User-Agent": "profile-readme"})
    if os.getenv("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    data = {r["name"]: r["stargazers_count"] for r in json.load(urllib.request.urlopen(req, timeout=30))}
    cache.write_text(json.dumps(data, indent=1, sort_keys=True))
    return data


STARS = stars()


def t(x, y, s, size=14, fill=TEXT, weight=400, mono=False, anchor="start", cls="", extra=""):
    fam = "m" if mono else "s"
    return (f'<text x="{x}" y="{y}" class="{fam} {cls}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def svg(name, w, h, body, css="", title="", pad=(0, 0, 0)):
    """pad = transparent left, right, bottom gutter, so images can sit flush in the README."""
    left, right, bottom = pad
    vw, vh = w + left + right, h + bottom
    base = (f".s{{font-family:{SANS}}}.m{{font-family:{MONO};white-space:pre}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-left} 0 {vw} {vh}" width="{vw}" height="{vh}" role="img">'
        f"<title>{escape(title)}</title><style>{css}{base}</style>{body}</svg>", encoding="utf-8")


def star(x, y, n):
    if not n:
        return ""
    return (f'<path transform="translate({x} {y}) scale(.62)" fill="{AMBER}" d="M12 1.5l3.2 6.6 7.3 1-5.3 5.1 '
            f'1.3 7.2L12 18l-6.5 3.4 1.3-7.2L1.5 9.1l7.3-1z"/>' + t(x + 19, y + 12.5, str(n), 13, TEXT, 600))


# ---------------------------------------------------------------- hero
def hero():
    W, H = 840, 270
    xs, names = [90, 310, 530, 750], ["commit", "build", "scan", "deploy"]
    css = ("@keyframes run{0%,4%{transform:translateX(0)}20%,28%{transform:translateX(220px)}"
           "44%,52%{transform:translateX(440px)}68%,100%{transform:translateX(660px)}}"
           "@keyframes fade{0%,72%{opacity:1}76%,100%{opacity:0}}"
           "@keyframes fill{0%,4%{transform:scaleX(0)}20%,28%{transform:scaleX(.3333)}"
           "44%,52%{transform:scaleX(.6667)}68%,100%{transform:scaleX(1)}}"
           ".run{animation:run 9s ease-in-out infinite}.pk{animation:fade 9s linear infinite}"
           f".fill{{transform-origin:{xs[0]}px 0;animation:fill 9s ease-in-out infinite}}")
    b = f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="{INK}" stroke="{LINE}"/>'
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.1"/>' for x in range(540, 830, 18) for y in range(20, 150, 18))
    b += f'<g fill="#2f3742">{dots}</g>'
    b += t(40, 52, "DEVOPS ENGINEER AT POLYTEX TECHNOLOGIES", 12.5, LINK, 600, extra='letter-spacing="1.6"')
    b += t(37, 104, "Michael Goldenberg", 46, TEXT, 700, extra='letter-spacing="-1"')
    b += t(40, 138, "I build the delivery platforms other engineers ship on.", 18, "#c9d1d9")
    y = 200
    b += f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{CHIP}" stroke-width="4"/>'
    b += f'<rect class="fill" x="{xs[0]}" y="{y-2}" width="660" height="4" fill="{GREEN}"/>'
    for i, (x, n) in enumerate(zip(xs, names)):
        at = [2, 21, 45, 69][i]
        css += (f"@keyframes n{i}{{0%,{at}%{{opacity:0;transform:scale(.4)}}{at+3}%,96%{{opacity:1;transform:scale(1)}}"
                f"100%{{opacity:0;transform:scale(1)}}}}.n{i}{{transform-origin:{x}px {y}px;animation:n{i} 9s ease-out infinite}}")
        b += f'<circle cx="{x}" cy="{y}" r="15" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
        b += (f'<g class="n{i}"><circle cx="{x}" cy="{y}" r="16" fill="{GREEN}"/><path d="M{x-6} {y}l4.5 4.5 8-9" '
              f'fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')
        b += t(x, y + 40, n, 14, MUTED, 500, True, "middle")
    b += (f'<g class="run"><g class="pk"><circle cx="{xs[0]}" cy="{y}" r="22" fill="none" stroke="#4493f8" '
          'stroke-width="2.5" stroke-dasharray="34 104"><animateTransform attributeName="transform" type="rotate" '
          f'from="0 {xs[0]} {y}" to="360 {xs[0]} {y}" dur="1s" repeatCount="indefinite"/></circle></g></g>')
    svg("hero", W, H, b, css, "Michael Goldenberg, DevOps Engineer at Polytex Technologies")


# ---------------------------------------------------------------- featured
def featured():
    W, H = 840, 350
    cmd = "git push --force origin main"
    css = ("@keyframes type{0%,6%{width:0}26%,100%{width:270px}}.type{animation:type 10s steps(28) infinite}"
           "@keyframes pop{0%,30%{opacity:0;transform:translateY(10px)}34%,94%{opacity:1;transform:none}98%,100%{opacity:0}}"
           ".pop{animation:pop 10s ease-out infinite}"
           "@keyframes pop2{0%,48%{opacity:0}52%,94%{opacity:1}98%,100%{opacity:0}}.pop2{animation:pop2 10s infinite}"
           "@keyframes ctx{0%{transform:scaleX(.12)}80%,100%{transform:scaleX(.74)}}"
           ".ctx{transform-origin:478px 0;animation:ctx 10s ease-in-out infinite alternate}"
           "@keyframes use{0%{transform:scaleX(.2)}80%,100%{transform:scaleX(.46)}}"
           ".use{transform-origin:478px 0;animation:use 10s ease-in-out infinite alternate}")
    b = f'<rect width="{W}" height="{H}" rx="16" fill="{INDIGO}"/>'
    b += '<path d="M0 270C150 210 260 350 430 300S700 180 840 240V334a16 16 0 0 1-16 16H16a16 16 0 0 1-16-16z" fill="#4338ca"/>'
    b += t(36, 82, "claude-mods", 40, "#fff", 700, extra='letter-spacing="-1"')
    for i, l in enumerate(["Panels and guardrails for", "Claude Code. See what fills", "your context, and block the",
                           "commands you never want run."]):
        b += t(38, 124 + i * 26, l, 18, "#e0e7ff")
    x = 38
    for c, w in [("TypeScript", 96), ("Function hooks", 124), ("MIT", 50)]:
        b += f'<rect x="{x}" y="222" width="{w}" height="28" rx="14" fill="#fff" fill-opacity=".16"/>'
        b += t(x + w / 2, 241, c, 13, "#fff", 500, anchor="middle")
        x += w + 8
    b += f'<rect x="38" y="280" width="152" height="40" rx="10" fill="#fff"/>' + t(114, 305.5, "View on GitHub", 15, "#312e81", 600, anchor="middle")
    b += f'<g transform="translate(208 285) scale(1.35)">{star(0, 3, STARS.get("claude-mods", 0))}</g>'
    # terminal
    b += f'<rect x="392" y="34" width="414" height="282" rx="12" fill="{INK}"/>'
    b += "".join(f'<circle cx="{414+i*18}" cy="56" r="5" fill="{c}"/>' for i, c in enumerate([RED, AMBER, GREEN]))
    b += t(784, 60.5, "claude", 12.5, MUTED, mono=True, anchor="end")
    b += '<clipPath id="c"><rect class="type" x="430" y="80" width="270" height="26"/></clipPath>'
    b += t(414, 99, "$", 15, GREEN, 700, True) + f'<g clip-path="url(#c)">{t(432, 99, cmd, 15, TEXT, 400, True)}</g>'
    b += (f'<g class="pop"><rect x="414" y="118" width="370" height="58" rx="8" fill="#3a1020" stroke="{RED}"/>'
          f'<path d="M437 132l12 4.5v8c0 8-5 13.5-12 16-7-2.5-12-8-12-16v-8z" fill="{RED}"/>'
          '<path d="M432.5 142l9 9m0-9l-9 9" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>'
          + t(462, 143, "Blocked by guardrails", 15, "#fff", 600)
          + t(462, 163, "Force-push rewrites shared history", 13.5, "#fda4af") + "</g>")
    b += f'<g class="pop2">{t(414, 204, "Nothing ran. Your branch is safe.", 14, GREEN, 500)}</g>'
    for yy, lab, cls, col in [(236, "context", "ctx", AMBER), (270, "5h plan", "use", "#818cf8")]:
        b += t(414, yy + 9, lab, 13, MUTED, mono=True)
        b += f'<rect x="478" y="{yy}" width="306" height="10" rx="5" fill="{CHIP}"/>'
        b += f'<clipPath id="{cls}k"><rect x="478" y="{yy}" width="306" height="10" rx="5"/></clipPath>'
        b += f'<g clip-path="url(#{cls}k)"><rect class="{cls}" x="478" y="{yy}" width="306" height="10" fill="{col}"/></g>'
    svg("claude-mods", W, H, b, css, "claude-mods: panels and guardrails for Claude Code", (0, 0, 16))


# ---------------------------------------------------------------- small cards
CW, CH, AH = 412, 316, 190  # two cards + 16px gutter = 840


def card(repo, title, bg, art, css, lines, lang, side):
    b = f'<clipPath id="r"><rect width="{CW}" height="{CH}" rx="14"/></clipPath><g clip-path="url(#r)">'
    b += f'<rect width="{CW}" height="{CH}" fill="{PANEL}"/><rect width="{CW}" height="{AH}" fill="{bg}"/>{art}</g>'
    b += f'<rect x=".5" y=".5" width="{CW-1}" height="{CH-1}" rx="13.5" fill="none" stroke="{LINE}"/>'
    b += t(20, AH + 34, title, 20, TEXT, 700)
    for i, l in enumerate(lines):
        b += t(20, AH + 58 + i * 20, l, 14.5, "#c9d1d9")
    b += f'<circle cx="26" cy="{CH-20}" r="5" fill="{LANG[lang]}"/>' + t(38, CH - 15.5, lang, 13, MUTED)
    b += star(136, CH - 28, STARS.get(repo, 0))
    b += t(CW - 20, CH - 15.5, "View on GitHub", 13, LINK, 600, anchor="end")
    svg(repo, CW, CH, b, css, f"{title}: {' '.join(lines)}", (0, 8, 16) if side == "left" else (8, 0, 16))


def clip_agent():
    random.seed(4)
    css = ("@keyframes play{0%{transform:translateX(0)}60%,100%{transform:translateX(236px)}}.play{animation:play 7s linear infinite}"
           "@keyframes hot{0%,36%{fill:#7a1f35}42%,94%{fill:#fff}100%{fill:#7a1f35}}.hot{animation:hot 7s infinite}"
           "@keyframes ph{0%,50%{opacity:0;transform:translateX(-46px) scale(.7)}57%,94%{opacity:1;transform:none}100%{opacity:0;transform:none}}"
           ".ph{transform-origin:338px 95px;animation:ph 7s ease-out infinite}"
           "@keyframes w1{0%,60%{opacity:0}62%,100%{opacity:1}}@keyframes w2{0%,68%{opacity:0}70%,100%{opacity:1}}"
           ".w1{animation:w1 7s infinite}.w2{animation:w2 7s infinite}")
    a = t(24, 40, "chat activity", 14, "#5c1226", 600)
    for i in range(30):
        hot = 19 <= i <= 23
        h = [72, 104, 112, 96, 64][i - 19] if hot else random.randint(10, 36)
        a += f'<rect class="{"hot" if hot else "bar"}" x="{24+i*8}" y="{166-h}" width="5" height="{h}" rx="2.5" fill="{"#fff" if hot else "#7a1f35"}"/>'
    a += f'<g class="play"><rect x="24" y="50" width="2.5" height="120" fill="{INK}"/><circle cx="25.2" cy="50" r="5" fill="{INK}"/></g>'
    a += (f'<g class="ph"><rect x="292" y="16" width="92" height="158" rx="13" fill="{INK}"/>'
          '<rect x="298" y="22" width="80" height="50" rx="8" fill="#fb7185"/><circle cx="338" cy="42" r="9" fill="#fff"/>'
          '<path d="M320 72a18 16 0 0 1 36 0z" fill="#fff"/><rect x="298" y="76" width="80" height="92" rx="8" fill="#312e81"/>'
          '<path d="M298 142l20-24 16 16 20-26 24 28v24a8 8 0 0 1-8 8h-64a8 8 0 0 1-8-8z" fill="#6366f1"/>'
          + t(338, 98, "NO", 15, "#fff", 800, anchor="middle", cls="w1")
          + t(338, 116, "WAY", 15, AMBER, 800, anchor="middle", cls="w2") + "</g>")
    card("clip-agent", "clip-agent", "#ff6b7d", a, css,
         ["Finds the moment chat explodes in a stream", "and edits it into a captioned vertical short."], "Python", "left")


def idp():
    css = "@keyframes beat{0%,100%{transform:scale(1)}50%{transform:scale(1.04)}}.hub{transform-origin:311px 95px;animation:beat 2.4s ease-in-out infinite}"
    a = ""
    for i, n in enumerate(["Azure DevOps", "ServiceNow", "SonarQube", "Artifactory", "Confluence"]):
        y = 27 + i * 34
        p = f"M136 {y}C190 {y} 190 95 232 95"
        a += f'<path d="{p}" fill="none" stroke="#5eead4" stroke-opacity=".5" stroke-width="2"/>'
        for k in range(2):
            at = f'dur="2.8s" begin="{i*.37+k*1.4:.2f}s" repeatCount="indefinite"'
            a += (f'<circle r="4" fill="#fff" opacity="0"><animateMotion {at} path="{p}"/>'
                  f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" {at}/></circle>')
        a += f'<rect x="20" y="{y-13}" width="116" height="26" rx="8" fill="#0a4a42"/>' + t(78, y + 5, n, 13.5, "#ccfbf1", 500, anchor="middle")
    tiles = ["#99f6e4", "#c7d2fe", "#fde68a", "#fecdd3", "#99f6e4", "#c7d2fe"]
    a += (f'<g class="hub"><rect x="232" y="42" width="158" height="106" rx="14" fill="#fff"/>'
          + t(248, 68, "DevOps Hub", 16, "#0f3d37", 700)
          + "".join(f'<rect x="{248+(i%3)*44}" y="{80+(i//3)*28}" width="38" height="22" rx="5" fill="{c}"/>' for i, c in enumerate(tiles)) + "</g>")
    card("devops-idp", "DevOps Hub", "#0f766e", a, css,
         ["Internal developer portal: five systems", "behind one login, with approvals and AI."], "Python", "right")


def win_replace():
    css = ("@keyframes st{0%,18%{transform:scaleX(0)}26%,94%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
           "@keyframes nw{0%,30%{opacity:0;transform:translateX(-8px)}36%,94%{opacity:1;transform:none}100%{opacity:0}}"
           "@keyframes ok{0%,60%{opacity:0;transform:scale(.8)}65%,94%{opacity:1;transform:none}100%{opacity:0}}"
           ".ok{transform-origin:318px 157px;animation:ok 7s ease-out infinite}")
    a = '<rect x="24" y="20" width="364" height="154" rx="10" fill="#1c1917"/>'
    a += t(40, 44, "app.config", 13, "#a8a29e", mono=True)
    a += t(372, 44, "CRLF kept", 13, "#a8a29e", anchor="end") + '<path d="M24 56H388" stroke="#3b3633"/>'
    for i, k in enumerate(["api ", "web ", "jobs"]):
        y = 80 + i * 26
        a += t(40, y, f"{k} = ", 15, "#e7e5e4", mono=True) + t(110, y, "old-srv", 15, "#fca5a5", mono=True)
        css += f".s{i}{{transform-origin:107px 0;animation:st 7s {i*.3}s ease-out infinite both}}.w{i}{{animation:nw 7s {i*.3}s ease-out infinite both}}"
        a += f'<rect class="s{i}" x="107" y="{y-6}" width="68" height="2.5" fill="{RED}"/>'
        a += f'<g class="w{i}">{t(196, y, "new-srv", 15, "#86efac", 700, True)}</g>'
    a += f'<g class="ok"><rect x="264" y="138" width="108" height="28" rx="14" fill="{GREEN}"/>{t(318, 157, "changed", 13.5, "#052e1c", 700, anchor="middle")}</g>'
    card("ansible-win_replace", "win_replace", "#fcd34d", a, css,
         ["Ansible module for safe regex replace on", "Windows: keeps line endings and encoding."], "PowerShell", "left")


def telegram():
    """A person asks in chat, the robot checks Gmail, Calendar and Tasks, then answers."""
    css = ("@keyframes q{0%,3%{opacity:0;transform:translateY(8px)}7%,95%{opacity:1;transform:none}100%{opacity:0}}.q{animation:q 8s ease-out infinite both}"
           "@keyframes ty{0%,14%{opacity:0}17%,42%{opacity:1}44%,100%{opacity:0}}.ty{animation:ty 8s infinite both}"
           "@keyframes an{0%,44%{opacity:0;transform:translateY(8px)}49%,95%{opacity:1;transform:none}100%{opacity:0}}.an{animation:an 8s ease-out infinite both}"
           "@keyframes go{0%,15%{opacity:0}18%,42%{opacity:1}45%,100%{opacity:0}}.go{animation:go 8s infinite both}"
           "@keyframes bl{0%,44%,50%,100%{transform:scaleY(1)}47%{transform:scaleY(.1)}}.bl{transform-origin:0 92px;animation:bl 3.2s infinite}"
           "@keyframes bob{0%,100%{transform:none}50%{transform:translateY(-3px)}}.bob{animation:bob 3s ease-in-out infinite}")
    a = ""
    # links robot <-> services
    icons = [("Gmail", 38), ("Calendar", 95), ("Tasks", 152)]
    for i, (n, y) in enumerate(icons):
        p = f"M262 95C288 95 284 {y} 306 {y}"
        a += f'<path d="{p}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2"/><g class="go">'
        for k, kp in enumerate(["0;1", "1;0"]):
            a += (f'<circle r="4" fill="#fff"><animateMotion dur="1.1s" begin="{i*.18+k*.55:.2f}s" repeatCount="indefinite" '
                  f'keyPoints="{kp}" keyTimes="0;1" calcMode="linear" path="{p}"/></circle>')
        a += f'</g><rect x="306" y="{y-19}" width="92" height="38" rx="10" fill="#fff"/>' + t(338, y + 5, n, 13, "#1f2937", 600)
    a += '<rect x="314" y="31" width="18" height="14" rx="2.5" fill="#ea4335"/><path d="M315 33l8 6 8-6" fill="none" stroke="#fff" stroke-width="1.8"/>'
    a += '<rect x="314" y="87" width="17" height="17" rx="3" fill="#4285f4"/><path d="M314 92.500h17" stroke="#fff" stroke-width="1.8"/><path d="M319 98h7" stroke="#fff" stroke-width="2.2"/>'
    a += '<circle cx="323" cy="152" r="9" fill="#34a853"/><path d="M319 152l3 3 5-6" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    # robot
    a += (f'<g class="bob"><path d="M232 70v-12" stroke="{INK}" stroke-width="3"/><circle cx="232" cy="55" r="5" fill="{AMBER}"/>'
          f'<rect x="198" y="84" width="8" height="20" rx="4" fill="{INK}"/><rect x="258" y="84" width="8" height="20" rx="4" fill="{INK}"/>'
          f'<rect x="203" y="68" width="58" height="50" rx="15" fill="#fff"/><rect x="210" y="77" width="44" height="29" rx="10" fill="{INK}"/>'
          '<g class="bl" fill="#7dd3fc"><circle cx="223" cy="90" r="4"/><circle cx="241" cy="90" r="4"/></g>'
          '<path d="M227 99q5 4 10 0" fill="none" stroke="#7dd3fc" stroke-width="2" stroke-linecap="round"/>'
          f'<path d="M214 140a18 17 0 0 1 36 0z" fill="#fff"/></g>')
    # person and chat
    a += '<circle cx="36" cy="40" r="18" fill="#0b4f75"/><circle cx="36" cy="35" r="7" fill="#fde1c8"/><path d="M24 52a12 11 0 0 1 24 0 18 18 0 0 1-24 0z" fill="#fde1c8"/>'
    a += '<g class="q"><path d="M66 34l-7 6 7 6z" fill="#dcf8c6"/><rect x="64" y="23" width="124" height="34" rx="12" fill="#dcf8c6"/>' + t(126, 45, "What's my day?", 14, "#14361f", 500, anchor="middle") + "</g>"
    a += '<g class="ty"><rect x="130" y="84" width="58" height="30" rx="12" fill="#fff"/>'
    for i in range(3):
        a += f'<circle cx="{147+i*12}" cy="99" r="3.5" fill="#64748b"><animate attributeName="opacity" values=".25;1;.25" dur=".9s" begin="{i*.2:.1f}s" repeatCount="indefinite"/></circle>'
    a += '</g><g class="an"><path d="M186 93l8 6-8 6z" fill="#fff"/><rect x="24" y="76" width="164" height="82" rx="12" fill="#fff"/>'
    for i, l in enumerate(["10:00 Standup", "2 unread emails", "1 task due today"]):
        a += t(38, 99 + i * 22, l, 14, "#1f2937", 500)
    a += "</g>"
    card("self-hosted-ai-assistant", "Telegram AI assistant", "#229ed9", a, css,
         ["A bot on a local LLM that reads my Gmail", "and runs my Calendar and Tasks from chat."], "Python", "right")


# ---------------------------------------------------------------- rows, stack, links
ROWS = [
    ("grafana-alerts", "Terraform module that writes the alert rules for every server from one config file"),
    ("grafana-azure-bridge", "Turns Grafana alerts into Azure DevOps work items for whoever is on call"),
    ("telegram-agent-aws", "AWS ingest path in Terraform, under $0.05 a month. I directed, Claude Code wrote it"),
    ("reelkit", "Script-to-video pipeline with voice, templates and sound, driven by Claude Code"),
    ("opus-eye", "A photoreal reptile eye made only with code: Python, Blender and Claude"),
    ("telegram-bot-starter", "Your own Telegram bot in a few lines of Python, with a tutorial for non-coders"),
]


def rows():
    for repo, desc in ROWS:
        b = f'<rect x=".5" y=".5" width="839" height="59" rx="11" fill="{PANEL}" stroke="{LINE}"/>'
        b += t(20, 36, repo, 16, TEXT, 600) + t(214, 36, desc, 14.5, "#c9d1d9")
        b += '<path d="M806 24l7 6.5-7 6.5" fill="none" stroke="#4493f8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        svg("row-" + repo, 840, 60, b, title=f"{repo}: {desc}")


STACK = [
    ("Ship", ["Azure DevOps", "GitHub Actions", "ArgoCD", "Helm", "Artifactory", "SonarQube"]),
    ("Run", ["Azure", "AWS", "Kubernetes", "OpenShift", "Docker", "Linux", "Windows Server"]),
    ("Automate", ["Terraform", "Ansible", "Python", "Bash", "PowerShell"]),
    ("Watch", ["Grafana", "Prometheus", "Loki", "Elastic"]),
]


def stack():
    b = f'<rect x=".5" y=".5" width="839" height="203" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
    for i, (lab, items) in enumerate(STACK):
        y = 22 + i * 42
        b += t(24, y + 21, lab, 15, LINK, 600)
        x = 122
        for it in items:
            w = round(len(it) * 7.7 + 26)
            b += f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="8" fill="{CHIP}"/>' + t(x + w / 2, y + 21, it, 14, TEXT, 500, anchor="middle")
            x += w + 8
    svg("stack", 840, 204, b, title="Tools: " + ", ".join(i for _, g in STACK for i in g))


LINKS = [("LinkedIn", f"https://www.linkedin.com/in/{USER}/"), ("Instagram", f"https://www.instagram.com/{USER}/")]


def links():
    for lab, _ in LINKS:
        b = f'<rect x=".5" y=".5" width="131" height="41" rx="10" fill="{PANEL}" stroke="{LINE}"/>' + t(66, 26.5, lab, 15, TEXT, 600, anchor="middle")
        svg("link-" + lab.lower(), 132, 42, b, title=lab)


def readme():
    gh = f"https://github.com/{USER}"
    alt = {"clip-agent": "clip-agent: finds the moment chat explodes in a stream and edits it into a vertical short",
           "devops-idp": "DevOps Hub: an internal developer portal putting five systems behind one login",
           "ansible-win_replace": "win_replace: Ansible module for safe regex replace on Windows",
           "self-hosted-ai-assistant": "Telegram AI assistant: a bot on a local LLM connected to Gmail, Calendar and Tasks"}
    cards = [f'<a href="{gh}/{r}"><img src="assets/{r}.svg" width="50%" alt="{a}"></a>' for r, a in alt.items()]
    md = ['<img src="assets/hero.svg" width="100%" alt="Michael Goldenberg, DevOps Engineer at Polytex Technologies. I build the delivery platforms other engineers ship on.">', "",
          "## Projects", "",
          f'<a href="{gh}/claude-mods"><img src="assets/claude-mods.svg" width="100%" alt="claude-mods: panels and guardrails for Claude Code"></a>'
          + "".join(cards), "", "## More projects", ""]
    md += [f'<a href="{gh}/{r}"><img src="assets/row-{r}.svg" width="100%" alt="{escape(r + ": " + d)}"></a>' for r, d in ROWS]
    md += ["", "## What I work with", "",
           f'<img src="assets/stack.svg" width="100%" alt="Tools: {", ".join(i for _, g in STACK for i in g)}">', "", '<p align="center">']
    md += [f'<a href="{u}"><img src="assets/link-{l.lower()}.svg" alt="{l}"></a>' for l, u in LINKS] + ["</p>", ""]
    (ROOT / "README.md").write_text("\n".join(md), encoding="utf-8")


for f in (hero, featured, clip_agent, idp, win_replace, telegram, rows, stack, links, readme):
    f()
print("built", len(list(OUT.glob("*.svg"))), "svgs")
