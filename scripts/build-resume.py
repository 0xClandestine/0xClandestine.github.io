#!/usr/bin/env python3
"""Build the resume(s).

Public resume (committed, site-facing): renders resume/public/resume.yaml
via rendercv.

Private resume (gitignored, never committed): merges the public resume.yaml
with the real DOX from .env (real name/address/phone/email + education +
award), then renders into resume/private/.

The repo never carries DOX: .env is gitignored, the merged YAML is written
under resume/private/ (also gitignored), and only rendercv's outputs are kept.

Usage (from the repo root, needs Python ≥ 3.12):

  python3 scripts/build-resume.py            # both resumes
  python3 scripts/build-resume.py --public   # public only
  python3 scripts/build-resume.py --private  # private only (needs .env)
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_YAML = ROOT / "resume" / "public" / "resume.yaml"
OUT_DIR = ROOT / "resume" / "private"
MERGED = OUT_DIR / "resume-private.merged.yaml"

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun",
     "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def parse_env(path: Path) -> dict:
    env = {}
    if not path.exists():
        sys.exit(f"missing {path} — copy .env.example to .env and fill it in")
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = re.sub(r"^export\s+", "", line)
        if "=" not in line:
            continue
        key, _, val = line.partition("=")
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        env[key.strip()] = val
    return env


def parse_date(text: str) -> str:
    """Accept '2019', 'Jan 2019', '2019-01' — rendercv handles all three."""
    part = text.strip().replace(",", "")
    if re.fullmatch(r"\d{4}", part):
        return int(part)
    if re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", part):
        return part
    month, _, year = part.partition(" ")
    month = month.strip().lower()
    if month not in MONTHS or not year.strip().isdigit():
        raise SystemExit(f"can't parse date {text!r} — use e.g. '2019' or 'Jan 2019'")
    return f"{int(year)}-{MONTHS[month]:02d}"


def format_phone(raw: str) -> str:
    digits = "".join(c for c in raw if c.isdigit())
    if len(digits) == 10:
        return f"+1-{digits[:3]}-{digits[3:6]}-{digits[6:]}"
    return raw


def render(args) -> None:
    """Run rendercv and surface its output; fail loudly."""
    cmd = ["rendercv", "render", *args]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    for line in (proc.stdout + proc.stderr).splitlines():
        if any(k in line for k in ("✓", "✗", "Error", "problem")):
            print(line.strip())
    if proc.returncode != 0:
        sys.exit(f"rendercv failed (exit {proc.returncode})")


def build_public() -> None:
    print("== public resume ==")
    render([str(PUBLIC_YAML),
            "--pdf-path", "resume.pdf",
            "--html-path", "resume.html",
            "--markdown-path", "resume.md"])


def build_private() -> None:
    print("== private resume ==")
    try:
        import ruamel.yaml
    except ImportError:
        sys.exit("ruamel.yaml not found — run with the brew python3.13 (`rendercv[full]`)")

    env = parse_env(ROOT / ".env")

    name = env.get("PRIVATE_NAME", "").strip()
    email = env.get("PRIVATE_EMAIL", "").strip()
    address = env.get("PRIVATE_ADDRESS_1", "").strip()
    city = env.get("PRIVATE_CITY", "").strip()
    state = env.get("PRIVATE_STATE", "").strip()
    phone_raw = env.get("PRIVATE_PHONE", "").strip()
    school = env.get("PRIVATE_EDUCATION_SCHOOL", "").strip()
    degree = env.get("PRIVATE_EDUCATION_DEGREE", "").strip()
    dates = env.get("PRIVATE_EDUCATION_DATES", "").strip()
    award = env.get("PRIVATE_AWARDS", "").strip()
    award_year = env.get("PRIVATE_AWARDS_YEAR", "").strip()
    references = env.get("PRIVATE_REFERENCES", "").strip()

    missing = [k for k, v in {
        "PRIVATE_NAME": name, "PRIVATE_EMAIL": email, "PRIVATE_CITY": city,
        "PRIVATE_STATE": state, "PRIVATE_EDUCATION_SCHOOL": school,
        "PRIVATE_EDUCATION_DEGREE": degree,
        "PRIVATE_EDUCATION_DATES": dates, "PRIVATE_AWARDS": award,
        "PRIVATE_AWARDS_YEAR": award_year,
    }.items() if not v]
    if missing:
        sys.exit("missing in .env: " + ", ".join(missing))

    ryaml = ruamel.yaml.YAML(typ="rt", pure=True)
    public = ryaml.load(PUBLIC_YAML.read_text())
    cv = public["cv"]

    # Header / contact
    cv["name"] = name
    cv["email"] = email
    cv["location"] = f"{city}, {state}"
    if phone_raw:
        cv["phone"] = format_phone(phone_raw)
    if address:
        # Keep the rendered connections row narrow: address as a plain connection.
        cv["custom_connections"] = [{
            "fontawesome_icon": "home",
            "placeholder": address,
            "url": None,
        }]

    # Education
    if " - " in dates:
        start_raw, _, end_raw = dates.partition(" - ")
        start, end = parse_date(start_raw), parse_date(end_raw)
        cv["sections"]["education"] = [{
            "institution": school,
            "area": "Business Administration",
            "degree": degree,
            "start_date": start,
            "end_date": end,
        }]

        # Long degrees don't fit the narrow degree column — render it inline.
        design = public.setdefault("design", {})
        templates = design.setdefault("templates", {})
        templates["education_entry"] = {
            "degree_column": None,
            "main_column": "**INSTITUTION**, DEGREE\nSUMMARY\nHIGHLIGHTS",
            "date_and_location_column": "LOCATION\nDATE",
        }

    # References fit on one page: tighten the vertical margins (private only)
    design = public.setdefault("design", {})
    page = design.setdefault("page", {})
    page["top_margin"] = "0.4in"
    page["bottom_margin"] = "0.4in"
    # Tighten line density so References pulls up onto page 1
    typography = design.setdefault("typography", {})
    typography["line_spacing"] = "0.4em"

    # Awards — render like the other dated entries: title on the left, year right
    if award:
        cv["sections"]["awards"] = [{
            "name": award,
            "date": int(award_year) if award_year.isdigit() else award_year,
        }]

    # References — private only; never on the public resume
    if references:
        entries = []
        for line in (ref.strip() for ref in references.split(";")):
            if not line:
                continue
            # "Project — Name, handle[: role]" — keep project + contact, drop the role
            project, _, contact = line.partition(" — ")
            if ": " in contact:
                contact = contact.rsplit(": ", 1)[0].strip()
            # Split "Name, handle"; "@handle (Network)" → "Network: @handle"
            person, sep, handle = contact.partition(", ")
            if "@" in handle and not handle.startswith("@"):
                handle = f"**Email:** {handle}"
            handle_match = re.match(r"^(\S+)\s*\(([^)]+)\)\s*$", handle)
            if handle_match:
                handle = f"**{handle_match.group(2)}:** {handle_match.group(1)}"
            if sep:
                entries.append({
                    "name": f"**{project.strip()}** — {person}",
                    "date": handle,
                })
            else:
                entries.append({
                    "name": f"**{project.strip()}**",
                    "date": contact,
                })
        cv["sections"]["references"] = entries
        # References render as rows (project left, contact right) with a left-aligned
        # info column so "Telegram:" / "Email:" prefixes line up
        design = public.setdefault("design", {})
        entries_design = design.setdefault("entries", {})
        entries_design["date_and_location_width"] = "6.5cm"
        entries_design["space_between_columns"] = "0.8em"
        typography = design.setdefault("typography", {})
        typography["date_and_location_column_alignment"] = "left"
        sections_design = design.setdefault("sections", {})
        sections_design["space_between_regular_entries"] = "0.6em"
        # Normal entries render the name verbatim so markdown bold can live in
        # the .env data (project names bold, anything else regular)
        templates = design.setdefault("templates", {})
        templates["normal_entry"] = {
            "main_column": "NAME\nSUMMARY\nHIGHLIGHTS",
            "date_and_location_column": "DATE",
        }

    # Order: summary, experience, education, awards, open_source, tools, references
    order = ["summary", "experience", "education", "awards",
             "open_source", "tools", "references"]
    sections = cv["sections"]
    ordered = {}
    for key in order:
        if key in sections:
            ordered[key] = sections[key]
    for key, value in sections.items():
        if key not in ordered:
            ordered[key] = value
    cv["sections"] = ordered

    OUT_DIR.mkdir(exist_ok=True)
    with open(MERGED, "w") as f:
        ryaml.dump(public, f)

    print(f"wrote {MERGED.relative_to(ROOT)}")

    render([str(MERGED),
            "--pdf-path", "resume-private.pdf",
            "--html-path", "resume-private.html",
            "--markdown-path", "resume-private.md"])

    for out in ("resume-private.pdf", "resume-private.html", "resume-private.md"):
        path = OUT_DIR / out
        print(f"{'wrote' if path.exists() else 'MISSING'}: {path.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", action="store_true", help="build only the public resume")
    parser.add_argument("--private", action="store_true", help="build only the private resume (needs .env)")
    args = parser.parse_args()

    want_public = args.public or not (args.public or args.private)
    want_private = args.private or not (args.public or args.private)

    if want_public:
        build_public()
    if want_private:
        try:
            build_private()
        except SystemExit as e:
            print(f"private resume skipped: {e}", file=sys.stderr)
            if args.private:
                sys.exit(1)
            return


if __name__ == "__main__":
    main()
