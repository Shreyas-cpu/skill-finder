#!/usr/bin/env python3
"""Search public agent-skill registries and print ranked candidates with popularity.

Usage: python3 find_skills.py "pdf form filling" [--limit 8] [--json]
Sources: skills.sh (installs), ClawHub (downloads), SkillsMP (GitHub stars).
GitHub-hosted results are enriched with live star counts (ungh.cc, then shields.io).
"""
import json, sys, urllib.parse, urllib.request, concurrent.futures as cf

UA = {"User-Agent": "skill-finder/1.0", "Accept": "application/json"}

def get(url, timeout=15):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:
        return {"__error__": str(e)}

def skills_sh(q):
    d = get("https://skills.sh/api/search?q=" + urllib.parse.quote(q))
    out = []
    for s in d.get("skills", []) or []:
        src = s.get("source", "")
        out.append({
            "platform": "skills.sh", "name": s.get("name"), "description": "",
            "repo": src if src.count("/") == 1 else None,
            "metric": "installs", "value": s.get("installs") or 0,
            "url": f"https://skills.sh/{s.get('id','')}",
            "install": f"npx skills add {src} --skill {s.get('skillId')}",
        })
    return out, d.get("__error__")

def clawhub(q):
    d = get("https://clawhub.ai/api/v1/search?q=" + urllib.parse.quote(q))
    out = []
    for s in d.get("results", []) or []:
        ref = (s.get("install") or {}).get("reference") or s.get("slug")
        out.append({
            "platform": "ClawHub", "name": s.get("displayName") or s.get("slug"),
            "description": (s.get("summary") or s.get("description") or "")[:160],
            "repo": None, "metric": "downloads", "value": s.get("downloads") or 0,
            "url": "https://clawhub.ai" + (s.get("canonicalUrl") or ""),
            "install": f"clawhub install {ref}",
        })
    return out, d.get("__error__")

def skillsmp(q):
    d = get("https://skillsmp.com/api/v1/skills/search?q=" + urllib.parse.quote(q))
    out = []
    for s in ((d.get("data") or {}).get("skills") or []):
        gh = s.get("githubUrl") or ""
        parts = gh.replace("https://github.com/", "").split("/")
        repo = "/".join(parts[:2]) if gh.startswith("https://github.com/") and len(parts) >= 2 else None
        out.append({
            "platform": "SkillsMP", "name": s.get("name"),
            "description": (s.get("description") or "")[:160], "repo": repo,
            "metric": "stars", "value": s.get("stars") or 0,
            "url": gh or s.get("skillUrl"), "install": None,
        })
    return out, d.get("__error__")

def stars(repo):
    d = get(f"https://ungh.cc/repos/{repo}")
    if isinstance(d.get("repo"), dict) and "stars" in d["repo"]:
        return d["repo"]["stars"]
    d = get(f"https://img.shields.io/github/stars/{repo}.json")
    return d.get("value")  # e.g. "203k" as a string fallback

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    q = " ".join(args)
    limit = 8
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
        args = [a for a in args if a != str(limit)]
        q = " ".join(args)
    results, errors = [], {}
    with cf.ThreadPoolExecutor(4) as ex:
        for name, fut in [(n, ex.submit(f, q)) for n, f in
                          [("skills.sh", skills_sh), ("ClawHub", clawhub), ("SkillsMP", skillsmp)]]:
            items, err = fut.result()
            if err: errors[name] = err
            results += items[:limit]
    repos = sorted({r["repo"] for r in results if r["repo"]})
    with cf.ThreadPoolExecutor(8) as ex:
        star_map = dict(zip(repos, ex.map(stars, repos)))
    for r in results:
        r["github_stars"] = star_map.get(r["repo"]) if r["repo"] else None
    if "--json" in sys.argv:
        print(json.dumps({"query": q, "results": results, "errors": errors}, indent=1))
        return
    print(f"# query: {q}")
    for r in results:
        gs = f" | GitHub ★ {r['github_stars']}" if r["github_stars"] is not None else ""
        print(f"- [{r['platform']}] {r['name']} | {r['metric']}: {r['value']}{gs} | {r['url']}"
              + (f" | install: {r['install']}" if r["install"] else "")
              + (f"\n    {r['description']}" if r["description"] else ""))
    for k, v in errors.items():
        print(f"! {k} unavailable: {v}")

if __name__ == "__main__":
    main()
