#!/usr/bin/env python3
"""Turn a skill folder (Claude Code or plain Agent Skills) into a Gemini-app upload folder.

    uv run scripts/convert_skill.py <skill-dir> <out-dir> [--name NEW-NAME]

What it does (see references/builder-mechanics.md for why):
- SKILL.md frontmatter is cut to `name` and `description`; other keys are dropped and reported.
- The name must be kebab-case.
- Every other file is copied FLAT into <out-dir> (Gemini keeps files by bare filename).
  Name collisions get the parent folders as a prefix (references/a/x.md -> a-x.md).
- Allowed types are copied as is: pdf csv py txt md + png jpg jpeg gif webp svg.
- Text-like files of other types (json, yaml, sh, js, html, ...) become `<file>.txt`.
- Office documents become PDF if LibreOffice (`soffice`) is on PATH, otherwise they are skipped.
- Anything else is skipped and reported.
- Paths in the SKILL.md body that point at copied files are rewritten to the flat names.
- Upload batches of at most 9.5 MB are listed (the browser tool's limit is 10 MB per call).

Prints a JSON report. Stdlib only.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ALLOWED = {".pdf", ".csv", ".py", ".txt", ".md"}
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
TEXTLIKE = {".json", ".jsonl", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".sh", ".bash",
            ".zsh", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".html", ".htm", ".xml", ".css", ".sql",
            ".rst", ".tex", ".typ", ".r", ".rb", ".go", ".rs", ".java", ".c", ".h", ".cpp", ".lua",
            ".ps1", ".bat", ".env.example", ".tsv", ".log", ".markdown", ".mdx"}
OFFICE = {".docx", ".doc", ".odt", ".rtf", ".pptx", ".ppt", ".odp", ".xlsx", ".xls", ".ods"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", ".DS_Store"}
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
BATCH_LIMIT = int(9.5 * 1024 * 1024)


def split_frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return {}, [], text
    return parse_yaml_subset(m.group(1)), m.group(1), m.group(2)


def parse_yaml_subset(block):
    """Top-level `key: value` pairs, including quoted values and `>`/`|` block scalars."""
    out, key, buf, style = {}, None, [], None
    lines = block.splitlines()

    def flush():
        if key is not None and style:
            joined = (" " if style == ">" else "\n").join(s.strip() for s in buf).strip()
            out[key] = joined

    for line in lines:
        top = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if top and not line.startswith((" ", "\t")):
            flush()
            key, val = top.group(1), top.group(2).strip()
            buf, style = [], None
            if val in (">", ">-", "|", "|-", ">+", "|+"):
                style = val[0]
            elif val == "":
                style = ">"  # nested mapping or list: keep raw text, marked as dropped anyway
            else:
                if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                    val = val[1:-1].replace('\\"', '"')
                out[key] = val
        elif key is not None and style:
            buf.append(line)
    flush()
    return out


def yaml_quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def flat_name(rel, used):
    name = rel.name
    if name.lower() == "skill.md":
        name = "-".join(rel.parts)
    if name not in used:
        return name
    parts = list(rel.parts)
    for i in range(len(parts) - 2, -1, -1):
        cand = "-".join(parts[i:])
        if cand not in used:
            return cand
    stem, n = rel.stem, 2
    while f"{stem}-{n}{rel.suffix}" in used:
        n += 1
    return f"{stem}-{n}{rel.suffix}"


def to_pdf(src, outdir):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(src)],
                           capture_output=True, timeout=180)
        made = Path(tmp) / (src.stem + ".pdf")
        if r.returncode != 0 or not made.exists():
            return None
        dest = outdir / made.name
        shutil.move(str(made), dest)
        return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill_dir", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--name", help="override the skill name (kebab-case)")
    ap.add_argument("--force", action="store_true", help="empty out_dir first if it exists")
    a = ap.parse_args()

    src = a.skill_dir.resolve()
    skill_md = src / "SKILL.md"
    if not skill_md.is_file():
        sys.exit(f"no SKILL.md in {src}")
    out = a.out_dir.resolve()
    if out.exists() and any(out.iterdir()):
        if not a.force:
            sys.exit(f"{out} is not empty (use --force)")
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    fm, _, body = split_frontmatter(skill_md.read_text(encoding="utf-8"))
    report = {"source": str(src), "out": str(out), "warnings": [], "dropped_frontmatter": [],
              "files": [], "skipped": [], "renamed_paths": {}}
    name = a.name or fm.get("name") or src.name
    desc = fm.get("description", "").strip()
    report["dropped_frontmatter"] = sorted(k for k in fm if k not in ("name", "description"))
    if not KEBAB.match(name):
        fixed = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        report["warnings"].append(f"name {name!r} is not kebab-case; using {fixed!r}")
        name = fixed
    if len(name) > 64:
        report["warnings"].append("name is over 64 characters (Gemini's limit is unverified)")
    if not desc:
        report["warnings"].append("description is empty; write one before uploading")
    if len(desc) > 1024:
        report["warnings"].append(f"description is {len(desc)} chars (Agent Skills limit is 1024)")

    used = {"SKILL.md"}
    mapping = {}
    for f in sorted(src.rglob("*")):
        rel = f.relative_to(src)
        if f.is_dir() or any(p in SKIP_DIRS for p in rel.parts) or f.name.startswith("."):
            continue
        if rel == Path("SKILL.md"):
            continue
        ext = "".join(f.suffixes[-1:]).lower()
        if ext in ALLOWED or ext in IMAGES:
            new = flat_name(rel, used)
            shutil.copy2(f, out / new)
        elif ext in TEXTLIKE or (ext == "" and is_text(f)):
            new = flat_name(rel.with_name(rel.name + ".txt"), used)
            shutil.copy2(f, out / new)
        elif ext in OFFICE:
            made = to_pdf(f, out)
            if not made:
                report["skipped"].append({"path": str(rel), "why": "office file; install LibreOffice or export to PDF"})
                continue
            new = made.name
            if new in used:
                alt = flat_name(rel.with_suffix(".pdf"), used)
                made.rename(out / alt)
                new = alt
        else:
            report["skipped"].append({"path": str(rel), "why": f"type {ext or '(none)'} not accepted"})
            continue
        used.add(new)
        mapping[str(rel)] = new
        report["files"].append({"name": new, "from": str(rel), "bytes": (out / new).stat().st_size})

    # Rewrite body paths, longest first, so references/a/x.md wins over x.md.
    for old in sorted(mapping, key=len, reverse=True):
        new = mapping[old]
        if old != new:
            pat = re.compile(r"(\$\{CLAUDE_PLUGIN_ROOT\}/|\./)?" + re.escape(old))
            if pat.search(body):
                body = pat.sub(new, body)
                report["renamed_paths"][old] = new
    if "${CLAUDE_PLUGIN_ROOT}" in body or "CLAUDE_" in body:
        report["warnings"].append("body still mentions CLAUDE_* variables; edit by hand")
    for word in ("Bash tool", "Read tool", "Write tool", "Edit tool", "subagent", "Task tool"):
        if word in body:
            report["warnings"].append(f"body mentions {word!r}, which Gemini doesn't have; reword")

    (out / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {yaml_quote(desc)}\n---\n\n{body.lstrip()}", encoding="utf-8")
    report["name"] = name
    report["description_chars"] = len(desc)

    # Upload batches: SKILL.md goes in the first one.
    items = [("SKILL.md", (out / "SKILL.md").stat().st_size)] + [(x["name"], x["bytes"]) for x in report["files"]]
    batches, cur, size = [], [], 0
    for n, b in items:
        if b > BATCH_LIMIT:
            report["warnings"].append(f"{n} is {b/1e6:.1f} MB, over one upload call's 10 MB; split or compress it")
        if cur and size + b > BATCH_LIMIT:
            batches.append(cur)
            cur, size = [], 0
        cur.append(str(out / n))
        size += b
    if cur:
        batches.append(cur)
    report["upload_batches"] = batches
    print(json.dumps(report, indent=2, ensure_ascii=False))


def is_text(path):
    try:
        chunk = path.read_bytes()[:4096]
        chunk.decode("utf-8")
        return b"\x00" not in chunk
    except (UnicodeDecodeError, OSError):
        return False


if __name__ == "__main__":
    main()
