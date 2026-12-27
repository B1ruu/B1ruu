import json, os, urllib.request, pathlib, html
def api(path):
    req = urllib.request.Request("https://api.github.com"+path, headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json","User-Agent":"profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)
user=api("/users/B1ruu")
repos=[]
page=1
while True:
    batch=api("/users/B1ruu/repos?type=owner&per_page=100&page="+str(page))
    repos.extend(batch)
    if len(batch)<100: break
    page+=1
repos=[r for r in repos if not r["private"] and not r["fork"]]
counts={}
for r in repos:
    if r["language"]: counts[r["language"]]=counts.get(r["language"],0)+1
metrics=[("Public repositories",user["public_repos"]),("Stars earned",sum(r["stargazers_count"] for r in repos)),("Followers",user["followers"])]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="200" viewBox="0 0 720 200" role="img"><title>Public GitHub repository statistics</title><rect width="720" height="200" rx="12" fill="#121632"/><g font-family="monospace" fill="#b1ccff"><text x="24" y="32" fill="#64f6d9" font-size="18">GITHUB / PUBLIC ACTIVITY</text>']
for i,(label,value) in enumerate(metrics):
    x=24+i*230
    svg.append(f'<text x="{x}" y="66" font-size="13">{label}</text><text x="{x}" y="102" font-size="30" fill="#ffffff">{value}</text>')
langs=" · ".join(f"{k} ({v})" for k,v in sorted(counts.items(),key=lambda kv:(-kv[1],kv[0]))[:4])
svg.append('<text x="24" y="140" font-size="13" fill="#64f6d9">Primary languages by repository count</text><text x="24" y="166" font-size="13">'+html.escape(langs)+'</text></g></svg>')
pathlib.Path("assets/stats.svg").write_text("".join(svg),encoding="utf-8")
