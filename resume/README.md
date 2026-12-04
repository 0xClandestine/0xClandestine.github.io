# Resume

`public/` — the committed, site-facing resume. `private/` — local-only notes and drafts,
gitignored, never deployed.

The source of truth is `public/resume.yaml` (rendercv, YAML → PDF/HTML/MD). Edit the YAML,
then re-render:

```bash
export PATH="$HOME/Library/Python/3.13/bin:$PATH"
rendercv render resume/public/resume.yaml \
  --pdf-path resume.pdf --html-path resume.html --markdown-path resume.md
```

This also leaves Typst/PNG preview artifacts under `public/rendercv_output/` (gitignored).

Notes:

- Requires Python ≥ 3.12 (rendercv 2.x). On this machine that's the brew python3.13.
- rendercv needs the `[full]` extra: `pip install "rendercv[full]"`.
- YAML gotcha: a colon followed by a space inside a plain scalar breaks the file.
  Quote any string containing `: ` in double quotes (or single quotes around apostrophes).
- The old hand-rolled pipeline (`scripts/build-resume.py`, the `resume-print.*` variants)
  was retired in favor of rendercv.
