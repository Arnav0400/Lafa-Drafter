"""Render article.md as a small, static GitHub Pages site."""

from html import escape
from pathlib import Path
from urllib.parse import unquote, urlparse
import re

from markdown_it import MarkdownIt


ROOT = Path(__file__).resolve().parent
URL = "https://arnav0400.github.io/Lafa-Drafter/"


def main():
    markdown = (ROOT / "article.md").read_text(encoding="utf-8")
    renderer = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = renderer.parse(markdown)
    headings = [
        tokens[index + 1].content
        for index, token in enumerate(tokens[:-1])
        if token.type == "heading_open" and token.tag == "h1"
    ]
    if len(headings) != 1:
        raise ValueError("The article must contain exactly one top-level heading.")
    title = headings[0]

    for token in tokens:
        for child in token.children or []:
            if child.type != "image":
                continue
            src = child.attrGet("src")
            parsed = urlparse(src)
            if parsed.scheme or parsed.netloc:
                continue
            asset = (ROOT / unquote(parsed.path)).resolve()
            if ROOT not in asset.parents or not asset.is_file():
                raise ValueError(f"Missing local article image: {src}")

    body = renderer.render(markdown)
    for chart in ("lafa-throughput-concurrency", "lafa-acceptance-datasets"):
        desktop_src = f"assets/{chart}.png"
        mobile_src = f"assets/{chart}-mobile.png"
        if (ROOT / mobile_src).is_file():
            body = re.sub(
                rf'<img src="{re.escape(desktop_src)}"[^>]*>',
                lambda match, src=mobile_src: (
                    '<picture><source media="(max-width: 600px)" '
                    f'srcset="{src}">'
                    + match.group(0)
                    + "</picture>"
                ),
                body,
            )
    first_paragraph = next(
        (
            tokens[index + 1].content
            for index, token in enumerate(tokens[:-1])
            if token.type == "paragraph_open"
        ),
        title,
    )
    description = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", first_paragraph)
    description = re.sub(r"[*_`]", "", description)
    description = " ".join(description.split())[:240]
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · LAFA</title>
  <meta name="description" content="{escape(description, quote=True)}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{escape(title, quote=True)}">
  <meta property="og:description" content="{escape(description, quote=True)}">
  <meta property="og:url" content="{URL}">
  <link rel="canonical" href="{URL}">
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <main>
    <nav aria-label="Back to homepage">
      <a href="https://arnav0400.github.io/">← Home</a>
    </nav>
    <article>
{body}
    </article>
  </main>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"Built index.html from article.md ({len(markdown.split())} words).")


if __name__ == "__main__":
    main()
