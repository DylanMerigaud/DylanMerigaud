"""Rewrite the contributions list in README.md from merged pull requests to other people's repos."""
import json, os, re, urllib.parse, urllib.request

USER = "DylanMerigaud"
START, END = "<!-- contributions:start -->", "<!-- contributions:end -->"


def search(page):
    q = f"author:{USER} is:pr is:merged -user:{USER}"
    url = f"https://api.github.com/search/issues?q={urllib.parse.quote(q)}&per_page=100&page={page}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)["items"]


def main():
    counts = {}
    page = 1
    while True:
        items = search(page)
        for it in items:
            repo = it["repository_url"].split("/repos/")[1]
            counts[repo] = counts.get(repo, 0) + 1
        if len(items) < 100:
            break
        page += 1
    lines = [
        " · ".join(
            f"[{r if len(r.split('/')[1]) < 4 else r.split('/')[1]}](https://github.com/{r}/pulls?q=is%3Apr+author%3A{USER}+is%3Amerged)"
            + (f" {n}" if n > 1 else "")
            for r, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))
        )
    ]
    readme = open("README.md").read()
    body = f"{START}\n" + "\n".join(lines) + f"\n{END}"
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), body, readme, flags=re.S)
    if new != readme:
        open("README.md", "w").write(new)
        print("updated")


if __name__ == "__main__":
    main()
