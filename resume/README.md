# Resume

`public/` — the committed, site-facing resume. `private/` — the local-only private resume
(gitignored, never deployed, never committed).

**One command builds both** (repo root, Python ≥ 3.12 — brew python3.13 on this machine):

```bash
export PATH="$HOME/Library/Python/3.13/bin:$PATH"
python3 scripts/build-resume.py
```

- `--public` — public only (`public/resume.yaml` → `public/resume.{pdf,html,md}`)
- `--private` — private only (`.env` + `public/resume.yaml` → `private/resume-private.*`)
- default — both

The public resume is rendered from `public/resume.yaml` (rendercv) and committed.
The private resume merges the public YAML with the real DOX from `.env` (gitignored:
name, address, phone, email, education, award) and renders into `private/`.

Both renders also leave Typst/PNG preview artifacts under `rendercv_output/`
(gitignored — safe to leave behind).

Notes:

- `.env` must contain the `PRIVATE_*` keys from `.env.example` — copy the example and fill in.
  The merged YAML is written to `private/resume-private.merged.yaml` (gitignored).
- rendercv needs the `[full]` extra: `pip install "rendercv[full]"`.
- YAML gotcha: a colon followed by a space inside a plain scalar breaks the file.
  Quote any string containing `: ` in double quotes (or single quotes around apostrophes).
- The old hand-rolled pipeline (v1 `scripts/build-resume.py` and the `resume-print.*`
  variants) was retired; the current `scripts/build-resume.py` here is the rendercv driver.

Never commit `.env` or anything under `resume/private/`.
