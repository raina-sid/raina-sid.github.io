"""Post-render step: make the built site easier for agents to read.

1. llms.txt: replace Quarto's flat, unordered title list with sections, newest posts first, and a
   one-line description per page (taken from each page's own front matter).
2. Every HTML page: a <link rel="alternate" type="text/markdown"> to its clean markdown twin.
3. Every HTML page: JSON-LD (BlogPosting for posts, Person and WebSite for the home page).

Reads only front matter and the built files. Idempotent: running it twice changes nothing.
No network access, no dependencies beyond the standard library.
"""
import json
import os
import re
from pathlib import Path

SITE = "https://raina-sid.github.io"
OUT = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
AUTHOR = {
    "@type": "Person",
    "name": "Siddharth Raina",
    "url": SITE + "/",
    "sameAs": ["https://github.com/raina-sid", "https://www.linkedin.com/in/sidraina89/"],
}
CODE = [
    ("inspect-eval-replications", "https://github.com/raina-sid/inspect-eval-replications",
     "Environments, scorers and the audit that re-derives every published figure from raw logs."),
    ("inspect-evals-uncertainty", "https://github.com/raina-sid/inspect-evals-uncertainty",
     "Census of error bars in Inspect Evals, effect sizes, and benign-intervals/ (code and tests for the AgentDojo post)."),
]


def front_matter(path):
    text = Path(path).read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
    meta = {}
    for line in (m.group(1) if m else "").split("\n"):
        k = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if not k:
            continue
        key, val = k.group(1), k.group(2).strip()
        if val.startswith('"') and val.endswith('"'):
            try:
                val = json.loads(val)
            except ValueError:
                val = val[1:-1]
        elif val.startswith("[") and val.endswith("]"):
            val = [v.strip().strip('"') for v in val[1:-1].split(",") if v.strip()]
        meta[key] = val
    return meta


def one_line(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def site_description():
    m = re.search(r'^\s*description:\s*"([^"]*)"', Path("_quarto.yml").read_text(), flags=re.M)
    return m.group(1) if m else ""


def pages():
    items = []
    for f in sorted(Path("posts").glob("*.qmd")):
        meta = front_matter(f)
        if str(meta.get("draft", "")).lower() == "true":
            continue
        meta["_path"] = f"posts/{f.stem}"
        meta["_kind"] = "post"
        items.append(meta)
    items.sort(key=lambda m: str(m.get("date", "")), reverse=True)
    return items


def write_llms_txt(posts):
    path = OUT / "llms.txt"
    if not path.exists():
        return
    header = ["# Siddharth Raina", "",
              "> " + site_description(),
              "",
              "Every post is a case with the same shape: a number that was easy to compute and wrong to believe, "
              "until it was re-derived from the raw outputs. Each page has a clean markdown version at the same address "
              "with .llms.md in place of .html."]
    home = front_matter("index.qmd")
    method = front_matter("method.qmd")
    lines = header + ["", "## Start here", "",
        f"- [{home.get('title', 'Siddharth Raina')}]({SITE}/index.llms.md): The casebook: for each post, the number, what I checked, and what it turned out to be.",
        f"- [{method.get('title')}]({SITE}/method.llms.md): {one_line(method.get('subtitle', ''))}. The checks the posts share, grouped by the claim they protect, plus uncertainty.",
        "", "## Posts, newest first", ""]
    for m in posts:
        lines.append(f"- [{one_line(m['title'])}]({SITE}/{m['_path']}.llms.md): {one_line(m.get('description', ''))}")
    lines += ["", "## Code", ""] + [f"- [{n}]({u}): {d}" for n, u, d in CODE]
    lines += ["", "## Optional", "", f"- [Writing]({SITE}/writing.llms.md): All posts, newest first.",
              f"- [Feed]({SITE}/writing.xml): RSS feed of the posts."]
    path.write_text("\n".join(lines) + "\n")


def jsonld_for(rel, meta, posts_meta):
    if rel == "index.html":
        return [{"@context": "https://schema.org", "@type": "WebSite", "name": "Siddharth Raina", "url": SITE + "/",
                 "description": site_description(), "inLanguage": "en-GB", "author": AUTHOR},
                dict(AUTHOR, **{"@context": "https://schema.org", "jobTitle": "AI evaluation and agent reliability",
                                "knowsAbout": ["LLM evaluation", "measurement validity", "agent reliability", "statistical uncertainty in evaluations"]})]
    if rel.startswith("posts/"):
        cats = meta.get("categories") or []
        return [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": one_line(meta["title"]),
                 "description": one_line(meta.get("description", "")), "datePublished": str(meta.get("date", "")),
                 "author": AUTHOR, "url": f"{SITE}/{rel}", "mainEntityOfPage": f"{SITE}/{rel}",
                 "keywords": cats if isinstance(cats, list) else [cats], "inLanguage": "en-GB",
                 "isPartOf": {"@type": "WebSite", "name": "Siddharth Raina", "url": SITE + "/"}}]
    if rel == "method.html":
        return [{"@context": "https://schema.org", "@type": "Article", "headline": one_line(meta.get("title", "")),
                 "description": one_line(meta.get("subtitle", "")), "author": AUTHOR, "url": f"{SITE}/{rel}", "inLanguage": "en-GB"}]
    return []


def annotate_html(posts_meta):
    sources = {"index.html": "index.qmd", "method.html": "method.qmd", "writing.html": "writing.qmd"}
    for p in posts_meta:
        sources[p["_path"] + ".html"] = p["_path"] + ".qmd"
    for rel, src in sources.items():
        f = OUT / rel
        if not f.exists():
            continue
        html = f.read_text()
        if "<!-- agent-readable -->" in html:
            continue
        meta = front_matter(src)
        twin = Path(rel).with_suffix("").name + ".llms.md"
        block = ["<!-- agent-readable -->",
                 f'<link rel="alternate" type="text/markdown" href="{twin}">']
        for obj in jsonld_for(rel, meta, posts_meta):
            block.append('<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>")
        html = html.replace("</head>", "\n".join(block) + "\n</head>", 1)
        f.write_text(html)


if __name__ == "__main__":
    ps = pages()
    write_llms_txt(ps)
    annotate_html(ps)
