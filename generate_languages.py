"""Genera language-targets.svg: commits de los ultimos 12 meses por lenguaje principal del repo (como profile-3d-contrib). Solo libreria estandar.
Uso: python generate_languages.py [salida.svg]   (env: GH_USER, GITHUB_TOKEN, DEMO=1 para datos de ejemplo)"""
import os, sys, json, urllib.request, urllib.error

USER = os.environ.get("GH_USER", "Wheatley06")
CODES = {"Java": "JAVA", "JavaScript": "JS", "TypeScript": "TS", "Python": "PY", "Solidity": "SOL", "C++": "C++", "C": "C", "C#": "C#",
         "HTML": "HTML", "CSS": "CSS", "Shell": "SH", "Go": "GO", "Rust": "RS", "Jupyter Notebook": "IPYNB", "PHP": "PHP", "Kotlin": "KT", "Dart": "DART"}
PAL = ["#22D3EE", "#FACC15", "#A78BFA", "#10B981"]

def api(path):
    h = {"User-Agent": "langs", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"): h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    return json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=h), timeout=30))

def fetch():
    """Igual que profile-3d-contrib: commits del ultimo anio agrupados por el lenguaje principal de cada repo."""
    h = {"User-Agent": "langs", "Authorization": "Bearer " + os.environ.get("GITHUB_TOKEN", "")}
    q = ("query($l:String!){user(login:$l){contributionsCollection{commitContributionsByRepository(maxRepositories:100)"
         "{repository{primaryLanguage{name}} contributions{totalCount}}}}}")
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": USER}}).encode(), h)
    d = json.load(urllib.request.urlopen(req, timeout=30))
    if d.get("errors"): raise RuntimeError(d["errors"])
    tot = {}
    for x in d["data"]["user"]["contributionsCollection"]["commitContributionsByRepository"]:
        lang = (x["repository"]["primaryLanguage"] or {}).get("name") or "Other"
        tot[lang] = tot.get(lang, 0) + x["contributions"]["totalCount"]
    if sum(tot.values()) == 0: raise RuntimeError("Sin commits en el periodo")
    return tot

def to_rows(tot):
    tot = dict(tot); none = tot.pop("Other", 0); s = sum(tot.values()) + none
    items = sorted(tot.items(), key=lambda kv: -kv[1]); rest = sum(v for _, v in items[4:]) + none
    rows = items[:4] + ([("Other", rest)] if rest > 0 else [])
    raw = [v * 100 / s for _, v in rows]; fl = [int(x) for x in raw]
    for j in sorted(range(len(rows)), key=lambda j: -(raw[j] - fl[j]))[:100 - sum(fl)]: fl[j] += 1
    return [("OTHER" if k == "Other" else CODES.get(k, k.upper()[:5]), k, p, "#94A3B8" if k == "Other" else PAL[j], v) for j, ((k, v), p) in enumerate(zip(rows, fl))]

def make(LANGS, demo=False):
    N = len(LANGS); W, H = 1200, 340; X0, PITCH, NC = 238, 19, 35; TX = 1090; RED = "#F87171"; D = 3 * N
    ROWS = [178 + 44 * (i - (N - 1) / 2) for i in range(N)]; mx = max(l[2] for l in LANGS) or 1
    POX = X0 + NC * PITCH + 16; PIX = X0 - 18
    def win(i, a="1", b="0"):
        s, e = i / N, i / N + .95 / N
        kt = [0, max(s - .0001, .0001), s, e, e + .0001, 1]; v = [b, b, a, a, b, b]
        if i == 0: kt = [0, e, e + .0001, 1]; v = [a, a, b, b]
        return f'<animate attributeName="opacity" values="{";".join(v)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" dur="{D}s" repeatCount="indefinite"/>'
    fl = lambda ds: f'<filter id="{ds[0]}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{ds[1]}" result="b"/><feMerge>{"<feMergeNode in=\"b\"/>" * ds[2]}<feMergeNode in="SourceGraphic"/></feMerge></filter>'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Language usage shown as target bars scanned by a turret">',
         '<defs>' + fl(("g", 2.2, 1)) + fl(("gb", 6, 3)) + fl(("gl", 3, 3)) + fl(("g2", 3.6, 1)) +
         '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#020617"/><stop offset="1" stop-color="#11152F"/></linearGradient>'
         '<linearGradient id="bd" x1="0" x2="1"><stop offset="0" stop-color="#7C3AED"/><stop offset=".48" stop-color="#22D3EE"/><stop offset="1" stop-color="#10B981"/></linearGradient>'
         '<linearGradient id="sc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22D3EE" stop-opacity="0"/><stop offset=".5" stop-color="#22D3EE" stop-opacity=".3"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></linearGradient>'
         '<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#22D3EE" stroke-opacity=".07"/><circle r="1.4" fill="#22D3EE" opacity=".2"/></pattern></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>',
         '<rect x="8" y="8" width="1184" height="324" rx="14" fill="#0A1226" fill-opacity=".55" stroke="url(#bd)" stroke-opacity=".5" stroke-width="1.2"/>',
         '<rect x="3" y="3" width="1194" height="334" rx="16" fill="none" stroke="url(#bd)" stroke-width="2" opacity=".76"><animate attributeName="opacity" values="0.5;0.94;0.5" dur="3.4s" repeatCount="indefinite"/></rect>',
         '<path d="M22 32V24Q22 22 24 22H44 M1156 22H1176Q1178 22 1178 24V32 M22 308V316Q22 318 24 318H44 M1156 318H1176Q1178 318 1178 316V308" fill="none" stroke="#22D3EE" stroke-width="1.5" opacity=".6"/>',
         '<path id="cl" d="M40 304H190" fill="none" stroke="#22D3EE" stroke-opacity=".4"/><path id="cr" d="M1160 304H1010" fill="none" stroke="#22D3EE" stroke-opacity=".4"/>',
         '<circle r="2.4" fill="#22D3EE" filter="url(#g)"><animateMotion dur="3.5s" repeatCount="indefinite"><mpath href="#cl"/></animateMotion></circle>',
         '<circle r="2.4" fill="#7C3AED" filter="url(#g)"><animateMotion dur="3.5s" begin="1.2s" repeatCount="indefinite"><mpath href="#cr"/></animateMotion></circle>',
         '<g font-family="monospace"><text x="36" y="40" fill="#22D3EE" font-size="12" letter-spacing="4">LANGUAGE TARGETS // CODE ANALYSIS<animate attributeName="fill-opacity" values="1;0.82;1;1;0.9;1" keyTimes="0;0.04;0.08;0.7;0.73;1" dur="6s" repeatCount="indefinite"/></text>',
         '<circle cx="1050" cy="36" r="3.4" fill="#10B981" filter="url(#g)"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>',
         f'<text x="1164" y="40" text-anchor="end" fill="#64748B" font-size="10" letter-spacing="2">{N} TARGETS // ONLINE</text>']
    for x, y, c, b in [(40, 66, "#22D3EE", 0), (1160, 66, "#7C3AED", .7), (40, 290, "#38BDF8", 1.2), (1160, 290, "#10B981", 1.9), (640, 24, "#22D3EE", .4)]:
        o.append(f'<circle cx="{x}" cy="{y}" r="2" fill="{c}"><animate attributeName="opacity" values="0;1;0" dur="2.5s" begin="{b}s" repeatCount="indefinite"/><animate attributeName="r" values="2;3.4;2" dur="2.5s" begin="{b}s" repeatCount="indefinite"/></circle>')
    SPK = [(14, -12), (18, -4), (16, 6), (10, -18), (6, 14), (20, 0), (12, 10)]; rows, fx = [], []
    for i, (code, name, pct, c, cnt) in enumerate(LANGS):
        cy = ROWS[i]; n = max(1, round(pct / mx * 30)); xe = X0 + n * PITCH - 2.5; d0 = .4 + i * .25; top = (i == 0); pt = f"{pct}%" if pct > 0 else "<1%"
        r = [f'<rect x="60" y="{cy-12}" width="84" height="24" rx="6" fill="#07111F" stroke="{c}" stroke-opacity="{1 if top else .8}" stroke-width="{1.6 if top else 1}"/>',
             f'<text x="102" y="{cy+4}" text-anchor="middle" fill="{c}" font-size="11" font-weight="bold" letter-spacing="2">{code}</text>',
             f'<text x="156" y="{cy+6}" fill="#E5E7EB" font-size="16" font-weight="bold">{pt.replace("<", "&lt;")}<animate attributeName="opacity" values="0;1" dur=".6s" begin="{d0}s" fill="freeze"/></text>',
             f'<ellipse cx="{PIX}" cy="{cy}" rx="5" ry="14" fill="none" stroke="#38BDF8" stroke-width="2.4" filter="url(#g)"><animate attributeName="ry" values="14;11;14" dur="1.6s" repeatCount="indefinite"/></ellipse>',
             f'<ellipse cx="{POX}" cy="{cy}" rx="5" ry="14" fill="none" stroke="#FB923C" stroke-width="2.4" filter="url(#g)"><animate attributeName="ry" values="11;14;11" dur="1.6s" repeatCount="indefinite"/></ellipse>',
             '<g>' + "".join(f'<rect x="{X0+k*PITCH}" y="{cy-10}" width="16" height="20" rx="3" fill="#11152F" stroke="#22D3EE" stroke-opacity=".14"/>' for k in range(NC)) + '</g>']
        cells = []
        for k in range(n):
            pulse = f'<animate attributeName="fill-opacity" values=".95;.3;.95" dur="1.2s" begin="{d0+n*.04+.5:.2f}s" repeatCount="indefinite"/>' if (top and k == n - 1) else ''
            cells.append(f'<rect x="{X0+k*PITCH}" y="{cy-10}" width="16" height="20" rx="3" fill-opacity="0"><animate attributeName="fill-opacity" values="0;.95" dur=".25s" begin="{d0+k*.04:.2f}s" fill="freeze"/>{pulse}</rect>')
        r.append(f'<g filter="url(#{"g2" if top else "g"})" fill="{c}">' + "".join(cells) + '</g>')
        rows.append(f'<g>{"".join(r)}{win(i, "1", ".8")}</g>')
        lab = f"TARGET: {name.upper()[:14]} // {pt} // {cnt} COMMITS".replace("<", "&lt;"); bw = len(lab) * 6.6 + 16; bx = xe + 24 if xe + 24 + bw < TX - 30 else xe - 14 - bw
        fx.append(f'<g><g filter="url(#gb)"><ellipse cx="{PIX}" cy="{cy}" rx="7" ry="16" fill="none" stroke="#38BDF8" stroke-width="7"/><ellipse cx="{POX}" cy="{cy}" rx="7" ry="16" fill="none" stroke="#FB923C" stroke-width="7"/></g>'
                  f'<ellipse cx="{PIX}" cy="{cy}" rx="5" ry="14" fill="none" stroke="#FFF" stroke-width="2.5"/><ellipse cx="{POX}" cy="{cy}" rx="5" ry="14" fill="none" stroke="#FFF" stroke-width="2.5"/>{win(i)}</g>')
        fx.append(f'<g><line x1="{TX-13}" y1="{cy}" x2="{xe+10:.1f}" y2="{cy}" stroke="{RED}" stroke-opacity=".56" stroke-width="8"/><line x1="{TX-13}" y1="{cy}" x2="{xe+10:.1f}" y2="{cy}" stroke="{RED}" stroke-width="2.2" filter="url(#gl)"/><line x1="{TX-13}" y1="{cy}" x2="{xe+10:.1f}" y2="{cy}" stroke="#FEE2E2" stroke-width=".9"/>{win(i)}</g>')
        imp = "".join(f'<rect x="{X0+k*PITCH}" y="{cy-10}" width="16" height="20" rx="3" fill="{RED}" fill-opacity="0"><animate attributeName="fill-opacity" values="0;.65;0" dur=".5s" repeatCount="indefinite"/></rect>' for k in range(max(0, n - 3), n))
        spk = "".join(f'<circle r="2" fill="{RED}"><animate attributeName="cx" values="{xe+1:.1f};{xe+1+dx:.1f}" dur=".6s" begin="{j*.08:.2f}s" repeatCount="indefinite"/><animate attributeName="cy" values="{cy};{cy+dy}" dur=".6s" begin="{j*.08:.2f}s" repeatCount="indefinite"/><animate attributeName="r" values="2;.4" dur=".6s" begin="{j*.08:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur=".6s" begin="{j*.08:.2f}s" repeatCount="indefinite"/></circle>' for j, (dx, dy) in enumerate(SPK))
        fx.append(f'<g>{imp}<circle cx="{xe+1:.1f}" cy="{cy}" r="6" fill="{RED}" opacity=".5" filter="url(#g)"><animate attributeName="r" values="5;9;5" dur=".5s" repeatCount="indefinite"/></circle>{spk}'
                  f'<circle cx="{xe+1:.1f}" cy="{cy}" r="9" fill="none" stroke="{RED}" stroke-width="1.2"/><path d="M{xe-8:.1f} {cy}h6M{xe+10:.1f} {cy}h6M{xe+1:.1f} {cy-14}v6M{xe+1:.1f} {cy+8}v6" stroke="{RED}" stroke-width="1.2"/>'
                  f'<rect x="{bx:.1f}" y="{cy-33}" width="{bw:.0f}" height="16" rx="3" fill="#07111F" stroke="{RED}" stroke-opacity=".7" stroke-width=".9"/>'
                  f'<text x="{bx+7:.1f}" y="{cy-21.5}" fill="{RED}" font-size="10" letter-spacing="1">{lab}</text>{win(i)}</g>')
        fx.append(f'<g><circle r="3.2" fill="#FFF" filter="url(#g)"><animateMotion path="M{X0} {cy}H{xe:.1f}" dur="{D}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;{i/N:.4f};{(i+.85)/N:.4f};1"/></circle>{win(i)}</g>')
    o.extend(rows)
    y0, y1 = ROWS[0] - 36, ROWS[-1] + 36
    o.append(f'<path d="M{TX} {y0}V{y1}" stroke="#1E293B" stroke-width="10" stroke-linecap="round"/><path d="M{TX} {y0}V{y1}" stroke="#0A1226" stroke-width="6" stroke-linecap="round"/>'
             + "".join(f'<circle cx="{TX}" cy="{y:.0f}" r="1.8" fill="#22D3EE" opacity=".25"><animate attributeName="opacity" values=".2;1;.2" dur="1.6s" begin="{k*.18:.2f}s" repeatCount="indefinite"/></circle>' for k, y in enumerate(range(int(y0) + 8, int(y1) - 4, 14))))
    o.extend(fx)
    kt = ["0"]; ys = [ROWS[0]]
    for i in range(N): kt += [f"{i/N:.4f}", f"{(i+.85)/N:.4f}"]; ys += [ROWS[i], ROWS[i]]
    kt.append("1"); ys.append(ROWS[0]); kt[1] = "0.0001" if N else kt[1]; kt = kt[:1] + kt[2:] if kt[1] == "0.0000" else kt
    ys = ys[:len(kt)]
    o.append(f'<g><animateTransform attributeName="transform" type="translate" values="{";".join(f"{TX} {y:.0f}" for y in ys)}" keyTimes="{";".join(kt)}" dur="{D}s" repeatCount="indefinite"/><g transform="scale(1.4) translate(0 6)">'
             '<path d="M-3 -26V-34" stroke="#94A3B8"/><circle cy="-35" r="2" fill="#F87171"><animate attributeName="opacity" values="1;.2;1" dur=".9s" repeatCount="indefinite"/></circle>'
             '<rect x="-12" y="-24" width="24" height="48" rx="11" fill="#0A1226" stroke="#94A3B8" stroke-width="1.4"/><path d="M-12 -6H-20L-24 8H-12M12 -6H20L24 8H12" fill="#1E293B" stroke="#64748B"/>'
             f'<circle cx="-2" cy="-6" r="6.5" fill="#07111F" stroke="{RED}"/><circle cx="-2" cy="-6" r="3.4" fill="{RED}" filter="url(#g)"><animate attributeName="r" values="3.4;2.4;3.4" dur="1.2s" repeatCount="indefinite"/></circle>'
             '<path d="M-6 10H2M-6 15H2M-6 20H2" stroke="#64748B" stroke-width="1.4"/></g></g>')
    o.append('<text x="36" y="326" fill="#38BDF8" font-size="10">signal.locked &gt; TURRET ONLINE<tspan fill="#22D3EE"> ▌<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>'
             f'<text x="1164" y="326" text-anchor="end" fill="#64748B" font-size="10">{"DEMO DATA // COMMITS BY LANGUAGE" if demo else "COMMITS BY REPO LANGUAGE // LAST 12 MONTHS"}</text></g>'
             '<rect x="10" y="0" width="1180" height="40" fill="url(#sc)" opacity=".5"><animate attributeName="y" values="0;300;0" dur="9s" repeatCount="indefinite"/></rect></svg>')
    return "\n".join(o)

if __name__ == "__main__":
    demo = False
    try: rows = to_rows(fetch())
    except Exception as e:
        if not os.environ.get("DEMO"): raise
        demo = True; rows = to_rows({"JavaScript": 177, "Java": 38, "Python": 15, "C#": 1, "Other": 2})
    out = sys.argv[1] if len(sys.argv) > 1 else "language-targets.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w").write(make(rows, demo)); print("demo" if demo else "live", "->", out, [(r[1], r[2]) for r in rows])
