"""Regenerate dark_mode.svg / light_mode.svg.

Stdlib only, no dependencies.
"""
import html

USER = "muhamedgad444-netizen"
W = 58  # info column width in characters

# SAINTV compass star (from SAINTV-SOUTH BrandLogo.jsx) as faceted ASCII, rendered at 10px/10px lines
ART = r"""
                       =
                       *
                      :#-
                      -#+
                      =#%
                      +#@.
                     :+#@-
                 .:-=++#@%*+-:
                 :+++++#@@@@@-
                :-**+++#@@@%+::
         :-=+*#@@@@@%*+#@@*+++++==--::
  :-=+*#@@@@@@@@@@@@@@###++++++++++++++==--::
  .::---==++++++++++++###@@@@@@@@@@@%%#*+=--:
            :::--=++*%@#++%@%**==-:.
                 -*%#%@#++=*%*
               .-=-. *@#+=  :=+:
                     -@#+-
                     .@#+:
                      %#+
                      +#=
                      -#:
                       #
                       +
                       :
""".strip("\n").split("\n")

PALETTES = {
    "dark": {"bg": "#0d1117", "bg2": "#161b22", "s1": "#ffffff", "s2": "#8b949e", "border": "#30363d", "h": "#58a6ff",
             "k": "#ffa657", "v": "#c9d1d9", "d": "#484f58"},
    "light": {"bg": "#ffffff", "bg2": "#f6f8fa", "s1": "#24292f", "s2": "#8c959f", "border": "#d0d7de", "h": "#0969da",
              "k": "#953800", "v": "#24292f", "d": "#afb8c1"},
}


def kv(key, val, width=W):
    dots = "." * max(width - len(key) - len(str(val)) - 3, 1)
    return [(f"{key}: ", "k"), (dots + " ", "d"), (str(val), "v")]


def rule(title=""):
    label = f"─ {title} " if title else ""
    return [(label, "h"), ("─" * (W - len(label)), "d")]


def info_lines():
    return [
        [(f"{USER.lower()}@github ", "h"), ("─" * (W - len(USER) - 8), "d")],
        [],
        kv("Role", "AI Full-Stack & LLM Engineer"),
        kv("Education", "Big Data @ Nile Univ. ('27)"),
        kv("Location", "Cairo, Egypt"),
        kv("Studio", "SAINTV (Web & 3D Commerce)"),
        kv("IDE", "VS Code, Antigravity"),
        [],
        rule("Skills"),
        kv("Languages.Code", "Python, JavaScript, SQL, Java, C++"),
        kv("AI.LLM", "Gemini API, Hybrid RAG, Agents, pgvector"),
        kv("AI.ML", "PyTorch, XGBoost, SHAP, Pandas, NumPy"),
        kv("Frontend", "React 19, Vite, Tailwind, Three.js / R3F"),
        kv("Backend", "FastAPI, Node.js, Express, Supabase"),
        kv("Data", "PySpark, Kafka, PostgreSQL (RLS/FTS), SQLite"),
        kv("Languages.Real", "Arabic, English"),
        [],
        rule("Featured"),
        kv("DevDocs-RAG", "Hybrid RAG Engine (pgvector + RRF)"),
        kv("Tiny AI Agent", "Native Tool-Calling Loop (9 SQLite Tools)"),
        kv("Maison Noir", "Bilingual E-Commerce & AI Concierge"),
        [],
        rule("Contact"),
        kv("Email", "muhamedgad444@gmail.com"),
        kv("LinkedIn", "linkedin.com/in/muhamed-gad-971b73394"),
        kv("GitHub", f"github.com/{USER}"),
        [],
        rule("Focus"),
        kv("Building", "Giza Plateau AI Tourist Guide & LLM Evals"),
        kv("Open To", "Junior AI / LLM & Full-Stack Roles"),
    ]


def render(mode):
    p = PALETTES[mode]
    art = "".join(f'<text x="61" y="{220 + i * 10}" xml:space="preserve">{html.escape(l)}</text>' for i, l in enumerate(ART))
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="860" height="645" viewBox="0 0 860 645" '
        'font-family="Consolas, Menlo, monospace" font-size="13px">',
        '<defs>',
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p["bg"]}"/><stop offset="1" stop-color="{p["bg2"]}"/></linearGradient>',
        f'<linearGradient id="star" gradientUnits="userSpaceOnUse" x1="0" y1="210" x2="0" y2="460"><stop offset="0" stop-color="{p["s1"]}"/><stop offset="1" stop-color="{p["s2"]}"/></linearGradient>',
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>',
        '<style>'
        '@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}'
        '@keyframes spin{from{transform:rotateY(0deg)}to{transform:rotateY(360deg)}}'
        '@keyframes pulse{0%,100%{opacity:.35}50%{opacity:.9}}'
        '.logo{animation:float 4s ease-in-out infinite}'
        '.tilt{perspective:900px;transform-box:fill-box;transform-origin:center;transform:rotateZ(23.5deg)}'
        '.spin{transform-box:fill-box;transform-origin:center;transform-style:preserve-3d;animation:spin 11s linear infinite}'
        '.glow{animation:pulse 3s ease-in-out infinite}'
        '@media(prefers-reduced-motion:reduce){.logo,.spin,.glow{animation:none}}'
        '</style>',
        '</defs>',
        f'<rect x="0.5" y="0.5" width="859" height="644" rx="12" fill="url(#bg)" stroke="{p["border"]}"/>',
        # terminal window chrome
        f'<line x1="1" y1="34" x2="859" y2="34" stroke="{p["border"]}"/>',
        '<circle cx="22" cy="17" r="6" fill="#ff5f56"/><circle cx="42" cy="17" r="6" fill="#ffbd2e"/>'
        '<circle cx="62" cy="17" r="6" fill="#27c93f"/>',
        f'<text x="430" y="21" text-anchor="middle" fill="{p["d"]}">{USER.lower()}@github: ~</text>',
        # Earth-like 23.5deg tilted 3D Y-axis spinning ASCII star logo
        '<g class="logo"><g class="tilt"><g class="spin">',
        f'<g class="glow" font-size="10px" font-weight="bold" xml:space="preserve" fill="{p["h"]}" filter="url(#glow)">{art}</g>',
        f'<g font-size="10px" font-weight="bold" xml:space="preserve" fill="url(#star)">{art}</g>',
        '</g></g></g>',
        f'<line x1="365" y1="55" x2="365" y2="620" stroke="{p["border"]}"/>',
    ]
    for i, segs in enumerate(info_lines()):
        if not segs:
            continue
        spans = "".join(f'<tspan fill="{p[c]}">{html.escape(t)}</tspan>' for t, c in segs)
        out.append(f'<text x="390" y="{58 + i * 19}" xml:space="preserve">{spans}</text>')
    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    assert len(ART) == 24 and max(map(len, ART)) <= 47
    for segs in info_lines():
        if segs:
            assert len("".join(t for t, _ in segs)) == W


if __name__ == "__main__":
    selfcheck()
    for mode in PALETTES:
        with open(f"{mode}_mode.svg", "w", encoding="utf-8") as f:
            f.write(render(mode))
    print("wrote dark_mode.svg, light_mode.svg")
