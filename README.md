# LAFA Drafter blog

A simple static article for <https://arnav0400.github.io/Lafa-Drafter/>.

The article lives in `article.md`. To rebuild after editing:

```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python build.py
```

Commit the updated Markdown, generated `index.html`, and any image changes.
GitHub Pages serves the repository root; no JavaScript or server is required.
