"""Draw a labelled 12-month contribution chart as dist/activity.svg."""
import json, os, urllib.request

USER = os.environ.get("GH_USER", "RikardoAnju")
QUERY = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
MONTHS = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()
INK, BLUE, DARK, GRAY, GRID = "#0f172a", "#1d6fe0", "#10315f", "#475569", "#c4defc"

req = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
    headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-chart"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]

days = [d for w in cal["weeks"] for d in w["contributionDays"]]
per_month = {}
for d in days:
    per_month[d["date"][:7]] = per_month.get(d["date"][:7], 0) + d["contributionCount"]
months = sorted(per_month)[-12:]
values = [per_month[m] for m in months]
active = sum(1 for d in days if d["contributionCount"])
top = max(values) or 1
best = values.index(max(values))

def text(x, y, s, size=13, fill=GRAY, weight=500, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'

def name(m):
    return MONTHS[int(m[5:]) - 1]

b = f'<rect x="2" y="2" width="892" height="356" rx="18" fill="#f9fbff" stroke="{INK}" stroke-width="2.5"/>'
b += text(36, 46, "Kontribusi 12 bulan terakhir", 20, INK, 800)
b += text(36, 70, "Jumlah commit, pull request, dan issue per bulan", 13)
for x, big, small in [(560, cal["totalContributions"], "total kontribusi"), (690, active, "hari aktif"),
                      (820, name(months[best]) if values[best] else "-", "bulan teraktif")]:
    b += text(x, 52, big, 30, BLUE, 800, "middle") + text(x, 72, small, 12, GRAY, 500, "middle")
BASE, H = 310, 180
b += f'<path d="M36 {BASE}H860" stroke="{GRID}" stroke-width="2"/>'
for i, (m, v) in enumerate(zip(months, values)):
    x = 50 + i * 68
    h = max(4, round(v / top * H)) if v else 0
    if h:
        r = min(4, h)
        b += f'<path d="M{x} {BASE}v{r-h}q0 {-r} {r} {-r}h{40-2*r}q{r} 0 {r} {r}v{h-r}z" fill="{DARK if i == best else BLUE}"/>'
    b += text(x + 20, BASE - h - 8, v, 13, INK, 700, "middle")
    b += text(x + 20, BASE + 20, name(m), 12, GRAY, 600, "middle")
    if i == 0 or m.endswith("-01"):
        b += text(x + 20, BASE + 36, m[:4], 11, GRAY, 500, "middle")

os.makedirs("dist", exist_ok=True)
with open("dist/activity.svg", "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="896" height="360" viewBox="0 0 896 360" font-family="Inter,-apple-system,\'Segoe UI\',Helvetica,Arial,sans-serif">{b}</svg>')
