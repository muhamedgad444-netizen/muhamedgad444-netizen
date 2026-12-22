"""Regenerate dark_mode.svg / light_mode.svg with live GitHub stats.

Runs daily via GitHub Actions. Stdlib only, no dependencies.
"""
import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USER = "muhamedgad444-netizen"
AGE = 23  # shortcut: static, bump yearly (or compute from a birthday if you add one)
JOINED_YEAR = 2025
W = 56  # info column width in characters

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

TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("ACCESS_TOKEN") or ""
PRIV_TOKEN = os.environ.get("ACCESS_TOKEN") or TOKEN


def gh(url, payload=None, token=None):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode() if payload else None,
        headers={"Authorization": f"Bearer {token or TOKEN}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req) as r:
        return r.status, json.loads(r.read() or "{}")


def graphql(query, variables=None, token=None):
    _, resp = gh("https://api.github.com/graphql", {"query": query, "variables": variables or {}}, token)
    if resp.get("errors"):
        raise RuntimeError(resp["errors"])
    return resp["data"]


def fetch_stats():
    yr_aliases = "\n".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y + 1}-01-01T00:00:00Z")'
        " { totalCommitContributions restrictedContributionsCount }"
        for y in range(JOINED_YEAR, datetime.now(timezone.utc).year + 1)
    )
    contrib = graphql(f'query {{ user(login: "{USER}") {{ {yr_aliases} }} }}')["user"]
    commits = sum(
        v["totalCommitContributions"] + v["restrictedContributionsCount"]
        for v in contrib.values()
    )
    u = graphql(f"""
    query {{
      user(login: "{USER}") {{
        id
        followers {{ totalCount }}
        repositories(first: 100, ownerAffiliations: OWNER) {{
          totalCount
          nodes {{ name stargazerCount isFork }}
        }}
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]) {{
          totalCount
        }}
      }}
    }}""", token=PRIV_TOKEN)["user"]
    stats = {
        "followers": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "contributed": u["repositoriesContributedTo"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        "commits": commits,
    }
    stats.update(loc([n["name"] for n in u["repositories"]["nodes"] if not n["isFork"]], u["id"]))
    return stats


LOC_QUERY = """
query($owner: String!, $name: String!, $id: ID!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef { target { ... on Commit {
      history(first: 100, author: {id: $id}, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes { oid additions deletions }
      }
    } } }
  }
}"""


IGNORE_EXT = (".lock", ".csv", ".parquet", ".min.js", ".min.css", ".map", ".svg", ".png", ".jpg", ".webp")
IGNORE_NAMES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock", "Cargo.lock"}
IGNORE_DIRS = ("node_modules/", "dist/", "build/", ".next/", "__pycache__/")


def _keep_file(path):
    base = path.rsplit("/", 1)[-1]
    return base not in IGNORE_NAMES and not path.endswith(IGNORE_EXT) and not any(d in path for d in IGNORE_DIRS)


def loc(repo_names, user_id):
    # shortcut: walks first 100 own repos on default branch; inspects >500-line commits to strip lockfiles/data
    add = rem = 0
    for name in repo_names:
        cursor = None
        try:
            while True:
                ref = graphql(LOC_QUERY, {"owner": USER, "name": name, "id": user_id, "cursor": cursor}, token=PRIV_TOKEN)["repository"]["defaultBranchRef"]
                if ref is None:
                    break
                h = ref["target"]["history"]
                for n in h["nodes"]:
                    if n["additions"] + n["deletions"] <= 500:
                        add += n["additions"]
                        rem += n["deletions"]
                    else:
                        _, c = gh(f"https://api.github.com/repos/{USER}/{name}/commits/{n['oid']}", token=PRIV_TOKEN)
                        for f in c.get("files", []):
                            if _keep_file(f["filename"]):
                                add += f["additions"]
                                rem += f["deletions"]
                if not h["pageInfo"]["hasNextPage"]:
                    break
                cursor = h["pageInfo"]["endCursor"]
        except Exception as e:
            print(f"loc {name}: {e}")
    return {"loc_add": add, "loc_del": rem, "loc": add - rem}


PALETTES = {
    "dark": {"bg": "#0d1117", "bg2": "#161b22", "s1": "#ffffff", "s2": "#8b949e", "border": "#30363d", "h": "#58a6ff",
             "k": "#ffa657", "v": "#c9d1d9", "d": "#484f58", "g": "#3fb950", "r": "#f85149"},
    "light": {"bg": "#ffffff", "bg2": "#f6f8fa", "s1": "#24292f", "s2": "#8c959f", "border": "#d0d7de", "h": "#0969da",
              "k": "#953800", "v": "#24292f", "d": "#afb8c1", "g": "#1a7f37", "r": "#cf222e"},
}


def kv(key, val, width=W):
    dots = "." * max(width - len(key) - len(str(val)) - 3, 1)
    return [(f"{key}: ", "k"), (dots + " ", "d"), (str(val), "v")]


def kv2(k1, v1, k2, v2):
    left = kv(k1, v1, 30)
    return left + [(" | ", "d")] + kv(k2, v2, 23)


def rule(title=""):
    label = f"─ {title} " if title else ""
    return [(label, "h"), ("─" * (W - len(label)), "d")]


def info_lines(s):
    n = lambda x: f"{x:,}"
    return [
        [(f"{USER.lower()}@github ", "h"), ("─" * (W - len(USER) - 8), "d")],
        [],
        kv("Role", "AI Full-Stack & LLM Engineer"),
        kv("Education", "Big Data @ Nile Univ. ('27)"),
        kv("Age", f"{AGE} years"),
        kv("Location", "Egypt"),
        kv("Studio", "SAINTV (Web & 3D Commerce)"),
        kv("IDE", "VS Code, Antigravity"),
        [],
        rule("Skills"),
        kv("Languages.Code", "Python, TypeScript, JS, C, SQL"),
        kv("AI.LLM", "Gemini API, RAG, Embeddings, Vector Search"),
        kv("AI.ML", "Pandas, NumPy, Matplotlib, Jupyter"),
        kv("Frontend", "React 19, Vite, Tailwind, Three.js / R3F"),
        kv("Backend", "FastAPI, Express, Node.js, Supabase"),
        kv("Data", "PySpark, Kafka, Parquet, PostgreSQL"),
        kv("Languages.Real", "Arabic, English"),
        [],
        rule("Featured"),
        kv("DevDocs-RAG", "Hybrid RAG Engine (100% Recall@5)"),
        kv("Maison Noir", "Bilingual Commerce & AI Concierge"),
        kv("Porsche Archive", "3D Automotive & Streetwear Store"),
        [],
        rule("Contact"),
        kv("Email", "muhamedgad444@gmail.com"),
        kv("GitHub", USER),
        [],
        rule("GitHub Stats"),
        kv2("Repos", f"{s['repos']} {{Contributed: {s['contributed']}}}", "Stars", n(s["stars"])),
        kv2("Commits", n(s["commits"]), "Followers", n(s["followers"])),
        [("Lines of Code: ", "k"), (n(s["loc"]), "v"), (" ( ", "d"),
         (n(s["loc_add"]) + "++", "g"), (", ", "d"), (n(s["loc_del"]) + "--", "r"), (" )", "d")],
    ]


def render(mode, stats):
    p = PALETTES[mode]
    art = "".join(f'<text x="61" y="{225 + i * 10}" xml:space="preserve">{html.escape(l)}</text>' for i, l in enumerate(ART))
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="660" viewBox="0 0 840 660" '
        'font-family="Consolas, Menlo, monospace" font-size="13px">',
        '<defs>',
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p["bg"]}"/><stop offset="1" stop-color="{p["bg2"]}"/></linearGradient>',
        f'<linearGradient id="star" gradientUnits="userSpaceOnUse" x1="0" y1="215" x2="0" y2="465"><stop offset="0" stop-color="{p["s1"]}"/><stop offset="1" stop-color="{p["s2"]}"/></linearGradient>',
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>',
        '<style>'
        '@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}'
        '@keyframes spin{from{transform:rotateX(0deg)}to{transform:rotateX(360deg)}}'
        '@keyframes pulse{0%,100%{opacity:.35}50%{opacity:.9}}'
        '.logo{animation:float 4s ease-in-out infinite}'
        '.spin{transform-box:fill-box;transform-origin:center;animation:spin 8s linear infinite}'
        '.glow{animation:pulse 3s ease-in-out infinite}'
        '@media(prefers-reduced-motion:reduce){.logo,.spin,.glow{animation:none}}'
        '</style>',
        '</defs>',
        f'<rect x="0.5" y="0.5" width="839" height="659" rx="12" fill="url(#bg)" stroke="{p["border"]}"/>',
        # terminal window chrome
        f'<line x1="1" y1="34" x2="839" y2="34" stroke="{p["border"]}"/>',
        '<circle cx="22" cy="17" r="6" fill="#ff5f56"/><circle cx="42" cy="17" r="6" fill="#ffbd2e"/>'
        '<circle cx="62" cy="17" r="6" fill="#27c93f"/>',
        f'<text x="420" y="21" text-anchor="middle" fill="{p["d"]}">{USER.lower()}@github: ~</text>',
        # animated ASCII star logo: floats + rotates around center with pulsing glow
        '<g class="logo"><g class="spin">',
        f'<g class="glow" font-size="10px" font-weight="bold" xml:space="preserve" fill="{p["h"]}" filter="url(#glow)">{art}</g>',
        f'<g font-size="10px" font-weight="bold" xml:space="preserve" fill="url(#star)">{art}</g>',
        '</g></g>',
        f'<line x1="365" y1="55" x2="365" y2="635" stroke="{p["border"]}"/>',
    ]
    for i, segs in enumerate(info_lines(stats)):
        if not segs:
            continue
        spans = "".join(f'<tspan fill="{p[c]}">{html.escape(t)}</tspan>' for t, c in segs)
        out.append(f'<text x="390" y="{58 + i * 19}" xml:space="preserve">{spans}</text>')
    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    assert len(ART) == 24 and max(map(len, ART)) <= 47
    sample = {"repos": 24, "contributed": 0, "stars": 6, "commits": 30,
              "followers": 1, "loc": 320526, "loc_add": 321218, "loc_del": 692}
    for segs in info_lines(sample)[:-1]:
        if segs:
            assert len("".join(t for t, _ in segs)) == W


if __name__ == "__main__":
    selfcheck()
    stats = fetch_stats()
    print("stats:", stats)
    for mode in PALETTES:
        with open(f"{mode}_mode.svg", "w", encoding="utf-8") as f:
            f.write(render(mode, stats))
    print("wrote dark_mode.svg, light_mode.svg")
