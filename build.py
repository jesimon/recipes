#!/usr/bin/env python3
"""Builds a page per recipe and the index from data/recipes.json.

Run: python3 build.py
Each recipe page carries schema.org Recipe data so Paprika can import it.
Hand-written pages (like banana-bread) are listed in HAND_PAGES and kept as they are.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
PUBLIC = ROOT / "public"
SITE = "Inspired by Good Food"

HAND_PAGES = [
    {"slug": "banana-bread", "name": "Best Banana Bread",
     "summary": "Ripe bananas, brown sugar and toasted walnuts", "categories": ["Breads"]},
]

e = html.escape


def page(r):
    ld = {
        "@context": "https://schema.org",
        "@type": "Recipe",
        "name": r["name"],
        "description": r["summary"],
        "author": {"@type": "Person", "name": "Jeremy Simon"},
        "recipeCategory": ", ".join(r["categories"]),
        "recipeIngredient": r["ingredients"],
        "recipeInstructions": [{"@type": "HowToStep", "text": s} for s in r["steps"]],
    }
    if r.get("yield"):
        ld["recipeYield"] = r["yield"]
    if r.get("image"):
        ld["image"] = f"https://our-recipes-09w8.onrender.com/images/{r['image']}"
    if r.get("source", {}).get("url"):
        ld["isBasedOn"] = r["source"]["url"]

    parts = [f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(r['name'])} · {SITE}</title>
<meta name="description" content="{e(r['summary'])}">
<link rel="stylesheet" href="../style.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<main>
<header class="site"><a href="../">{SITE}</a></header>
<article>
<h1>{e(r['name'])}</h1>
<p class="lede">{e(r['summary'])}</p>"""]
    meta = []
    if r.get("yield"):
        meta.append(f"<span>Makes <b>{e(r['yield'])}</b></span>")
    meta.append("<span>" + " · ".join(e(c) for c in r["categories"]) + "</span>")
    parts.append(f'<div class="meta">{"".join(meta)}</div>')
    if r.get("image"):
        parts.append(f'<img class="photo" src="../images/{e(r["image"])}" alt="{e(r["name"])}">')
    if r.get("intro"):
        parts.append(f"<p>{e(r['intro'])}</p>")
    if r.get("video"):
        parts.append(f'<p><a href="{e(r["video"])}">Watch the time-lapse video</a></p>')
    parts.append("<h2>Ingredients</h2>\n<ul class=\"ingredients\">")
    parts += [f'<li class="sub">{e(i.rstrip(":"))}</li>' if i.endswith(":") else f"<li>{e(i)}</li>" for i in r["ingredients"]]
    parts.append("</ul>\n<h2>Instructions</h2>\n<ol class=\"steps\">")
    parts += [f"<li>{e(s)}</li>" for s in r["steps"]]
    parts.append("</ol>")
    if r.get("notes"):
        parts.append(f'<h2>Notes</h2>\n<div class="notes">{e(r["notes"])}</div>')
    src = r.get("source")
    if src:
        link = f'<a href="{e(src["url"])}">{e(src["name"])}</a>' if src.get("url") else e(src["name"])
        parts.append(f'<p class="source">Adapted from {link}. Directions written in my own words.</p>')
    parts.append("</article>\n</main>\n</body>\n</html>\n")
    return "\n".join(parts)


def index(items):
    cats = sorted({c for r in items for c in r["categories"]})
    buttons = ['<button class="on" data-cat="">All</button>'] + [
        f'<button data-cat="{e(c)}">{e(c)}</button>' for c in cats]
    lis = [
        f'<li data-cats="{e("|".join(r["categories"]))}"><a href="{e(r["slug"])}/">{e(r["name"])}'
        f'<span>{e(r["summary"])}</span></a></li>'
        for r in sorted(items, key=lambda r: r["name"].lower())
    ]
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SITE}</title>
<meta name="description" content="Recipes from Jeremy and Suzanne's kitchen.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<main>
<h1>{SITE}</h1>
<p class="lede">Recipes from Jeremy and Suzanne's kitchen.</p>
<input id="q" type="search" placeholder="Search recipes" aria-label="Search recipes">
<div class="filters">{''.join(buttons)}</div>
<ul class="index" id="list">
{chr(10).join(lis)}
</ul>
<p id="none" hidden>No recipes match.</p>
</main>
<script>
const q=document.getElementById('q'),list=[...document.querySelectorAll('#list li')],btns=[...document.querySelectorAll('.filters button')];
let cat='';
function apply(){{const t=q.value.trim().toLowerCase();let n=0;
for(const li of list){{const ok=(!cat||li.dataset.cats.split('|').includes(cat))&&(!t||li.textContent.toLowerCase().includes(t));li.hidden=!ok;if(ok)n++;}}
document.getElementById('none').hidden=n>0;}}
q.addEventListener('input',apply);
btns.forEach(b=>b.addEventListener('click',()=>{{cat=b.dataset.cat;btns.forEach(x=>x.classList.toggle('on',x===b));apply();}}));
</script>
</body>
</html>
"""


def main():
    recipes = json.loads((ROOT / "data" / "recipes.json").read_text())
    for r in recipes:
        d = PUBLIC / r["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(r))
    (PUBLIC / "index.html").write_text(index(recipes + HAND_PAGES))
    print(f"Built {len(recipes)} recipe pages + index ({len(recipes) + len(HAND_PAGES)} recipes)")


if __name__ == "__main__":
    main()
