# AGENTS.md — 0xClandestine.github.io

The site has TWO hand-maintained sources of truth. Never change text in one without the other.

- `index.html` — the site (rail, About, Experience, Open source, Writing). Pure HTML with inline
  markup (`<strong>`, `<em>`, `<span class="term">`).
- `resume/public/resume.yaml` — the resume (rendercv YAML). Plain prose, no raw HTML — rendercv
  breaks on markup.

## Edit rules

- **Any text change to shared content MUST touch both files.** One source edited alone is a
  staleness bug — the resume silently drifts from the site.
- Keep the correspondence:

| Site (`index.html`) | Resume (`resume.yaml`) |
|---|---|
| About `.prose` lead | `cv.sections.summary` first entry |
| About `.prose` paragraphs | `cv.sections.summary` remaining entries |
| Experience timeline (`.tl-item`) | `cv.sections.experience` entries |
| Experience stack tags → `.stack` | The stack line, last highlight of each job |
| Open-source lead paragraph | `cv.sections.open_source` first entry |
| Open-source stat grid | the stats line (`number label` pairs joined by ` · `) |
| Name, headline, location, email, GitHub, X rail | `cv.name`, `cv.headline`, `cv.location`, `cv.email`, `cv.social_networks` |

- **Writing / tweet cards** — `index.html` only. The resume has no writing section.
- **Copy changes** (prose wording, today's roles, stats, dates): both files. **Site design** (CSS,
  layout, sections): `index.html` only. **Resume styling**: `resume.yaml` `design:` block only.
- Don't "fix" the YAML to match a stale `index.html` and vice versa; change both together.

## After editing

- Re-render the resume:

```bash
export PATH="$HOME/Library/Python/3.13/bin:$PATH"
rendercv render resume/public/resume.yaml \
  --pdf-path resume.pdf --html-path resume.html --markdown-path resume.md
rm -rf resume/public/rendercv_output
```

- Check the HTML parses (no unclosed tags) and the numbers match. Commit site + resume in one commit.
- YAML gotchas (rendercv validates strictly):
  - A colon followed by a space inside a plain scalar breaks the file. Quote any string containing `: ` in double quotes.
  - Keep sections as lists of entries; `cv.sections` does not accept extra keys.
  - The diagram values in `open_source` stats must remain `number label` pairs joined by ` · `.
