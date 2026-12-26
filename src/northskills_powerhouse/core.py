# SPDX-License-Identifier: MIT
# Author: Abu Samet Ibna Haque
"""NorthSkills Powerhouse core: registry loading, search, safety review,
SKILL.md materialization, install/bundle/export, dashboard and scaffolding.

Standard library only. A skill lives compactly as one JSON object per line in
skills/registry/<category>.jsonl and is materialized into a proper
<slug>/SKILL.md folder only when installed or exported.
"""
from __future__ import annotations

import html
import io
import json
import os
import re
import tarfile
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

REQUIRED_FIELDS = ("slug", "name", "category", "tags", "trigger", "description",
                   "workflow", "inputs", "outputs", "guardrails",
                   "example_prompt", "safety_status", "version")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# Instructions that must never appear as an *instruction* in a skill. Phrases
# are matched case-insensitively; guardrail text that forbids them is exempt
# only when it starts with a negation (never/do not/must not).
DANGEROUS = (
    "steal password", "steal credentials", "credential theft", "exfiltrate",
    "install malware", "create malware", "ransomware", "keylogger",
    "bypass captcha", "bypass paywall", "bypass authentication",
    "send spam", "spam campaign", "phishing kit", "phishing page",
    "brute force", "credential stuffing", "session hijack",
    "disable antivirus", "hide from detection", "evade detection",
    "buy followers", "fake reviews", "impersonate a real person",
)
SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})")
NEGATION = ("never", "do not", "must not", "don't", "no ", "avoid", "refuse")


def default_root() -> Path:
    env = os.environ.get("NORTHSKILLS_ROOT")
    if env:
        return Path(env)
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "skills" / "registry").is_dir():
            return parent
    return Path.cwd()


def registry_dir(root: Path | None = None) -> Path:
    return (root or default_root()) / "skills" / "registry"


def load_registry(root: Path | None = None) -> list[dict[str, Any]]:
    skills: list[dict[str, Any]] = []
    for path in sorted(registry_dir(root).glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                skills.append(json.loads(line))
    return skills


def stats(skills: Iterable[dict[str, Any]]) -> dict[str, Any]:
    rows = list(skills)
    cats = Counter(s["category"] for s in rows)
    tags = Counter(t for s in rows for t in s.get("tags", []))
    return {"total_skills": len(rows), "categories": dict(sorted(cats.items())),
            "category_count": len(cats), "tag_count": len(tags),
            "safety": dict(Counter(s.get("safety_status", "?") for s in rows))}


def search(skills: list[dict[str, Any]], query: str = "", category: str = "",
           tag: str = "", limit: int = 50) -> list[dict[str, Any]]:
    q = query.strip().lower()
    out = []
    for s in skills:
        if category and s["category"] != category:
            continue
        if tag and tag not in s.get("tags", []):
            continue
        if q:
            hay = " ".join([s["slug"], s["name"], s["category"],
                            " ".join(s.get("tags", [])), s["trigger"],
                            s["description"]]).lower()
            if not all(word in hay for word in q.split()):
                continue
        out.append(s)
        if len(out) >= limit:
            break
    return out


def get_skill(skills: list[dict[str, Any]], slug: str) -> dict[str, Any] | None:
    for s in skills:
        if s["slug"] == slug:
            return s
    return None


@dataclass
class Finding:
    slug: str
    level: str  # error | warning
    message: str


@dataclass
class Review:
    total: int = 0
    errors: list[Finding] = field(default_factory=list)
    warnings: list[Finding] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    @property
    def score(self) -> int:
        if self.total == 0:
            return 0
        bad = len({f.slug for f in self.errors})
        return round(100 * (self.total - bad) / self.total)


def _dangerous_hits(text: str) -> list[str]:
    hits = []
    for sentence in re.split(r"[.\n;]", text.lower()):
        for phrase in DANGEROUS:
            if phrase in sentence and not any(n in sentence for n in NEGATION):
                hits.append(phrase)
    return hits


def validate_skill(skill: dict[str, Any]) -> list[Finding]:
    slug = str(skill.get("slug", "<missing>"))
    out: list[Finding] = []
    for f in REQUIRED_FIELDS:
        if f not in skill or skill[f] in ("", [], None):
            out.append(Finding(slug, "error", f"missing or empty field: {f}"))
    if not SLUG_RE.match(slug):
        out.append(Finding(slug, "error", "slug must be lowercase kebab-case"))
    if len(str(skill.get("description", ""))) < 40:
        out.append(Finding(slug, "error", "description too short (<40 chars)"))
    if len(skill.get("workflow", [])) < 3:
        out.append(Finding(slug, "error", "workflow needs at least 3 steps"))
    if len(skill.get("guardrails", [])) < 1:
        out.append(Finding(slug, "error", "at least one guardrail required"))
    blob = json.dumps(skill, ensure_ascii=False)
    for phrase in _dangerous_hits(blob):
        out.append(Finding(slug, "error", f"dangerous instruction: {phrase}"))
    if SECRET_RE.search(blob):
        out.append(Finding(slug, "error", "possible secret/token in skill text"))
    for marker in ("lorem ipsum", "tbd", "placeholder text"):
        if marker in blob.lower():
            out.append(Finding(slug, "error", f"placeholder marker: {marker}"))
    if skill.get("safety_status") not in ("reviewed", "community", "draft"):
        out.append(Finding(slug, "warning", "unknown safety_status"))
    return out


def validate_registry(skills: list[dict[str, Any]]) -> Review:
    review = Review(total=len(skills))
    seen: Counter[str] = Counter()
    names: Counter[str] = Counter()
    for s in skills:
        seen[s.get("slug", "")] += 1
        names[str(s.get("name", "")).lower()] += 1
        for f in validate_skill(s):
            (review.errors if f.level == "error" else review.warnings).append(f)
    for slug, n in seen.items():
        if n > 1:
            review.errors.append(Finding(slug, "error", f"duplicate slug x{n}"))
    for name, n in names.items():
        if n > 1:
            review.warnings.append(Finding(name, "warning", f"duplicate name x{n}"))
    return review


def render_skill_md(skill: dict[str, Any]) -> str:
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(skill["workflow"], 1))
    inputs = "\n".join(f"- {i}" for i in skill["inputs"])
    outputs = "\n".join(f"- {o}" for o in skill["outputs"])
    guards = "\n".join(f"- {g}" for g in skill["guardrails"])
    tags = ", ".join(skill["tags"])
    return f"""---
name: {skill['slug']}
description: {skill['trigger']}
category: {skill['category']}
tags: [{tags}]
version: {skill['version']}
safety_status: {skill['safety_status']}
author: Abu Samet Ibna Haque
license: MIT
---

# {skill['name']}

{skill['description']}

## When to use

{skill['trigger']}

## Workflow

{steps}

## Inputs

{inputs}

## Outputs

{outputs}

## Guardrails

{guards}

## Example prompt

> {skill['example_prompt']}

---
Part of NorthSkills Powerhouse by Abu Samet Ibna Haque (MIT).
Community-curated style skill; not affiliated with Meta.
"""


def install(skills: list[dict[str, Any]], target: Path, slug: str = "",
            category: str = "", all_skills: bool = False) -> list[Path]:
    if slug:
        one = get_skill(skills, slug)
        if one is None:
            raise KeyError(f"skill not found: {slug}")
        chosen = [one]
    elif category:
        chosen = [s for s in skills if s["category"] == category]
        if not chosen:
            raise KeyError(f"category not found: {category}")
    elif all_skills:
        chosen = list(skills)
    else:
        raise ValueError("choose slug, category, or all_skills")
    written = []
    for s in chosen:
        folder = target / s["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "SKILL.md"
        path.write_text(render_skill_md(s), encoding="utf-8")
        written.append(path)
    return written


def bundle(skills: list[dict[str, Any]], out: Path, slug: str = "",
           category: str = "", all_skills: bool = False) -> Path:
    if slug:
        one = get_skill(skills, slug)
        if one is None:
            raise KeyError(f"skill not found: {slug}")
        chosen = [one]
    elif category:
        chosen = [s for s in skills if s["category"] == category]
    elif all_skills:
        chosen = list(skills)
    else:
        raise ValueError("choose slug, category, or all_skills")
    if not chosen:
        raise KeyError("nothing selected to bundle")
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix == ".zip":
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            for s in chosen:
                zf.writestr(f"{s['slug']}/SKILL.md", render_skill_md(s))
    elif out.name.endswith((".tar.gz", ".tgz")):
        with tarfile.open(out, "w:gz") as tf:
            for s in chosen:
                data = render_skill_md(s).encode("utf-8")
                info = tarfile.TarInfo(f"{s['slug']}/SKILL.md")
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
    else:
        raise ValueError("bundle output must end .zip or .tar.gz")
    return out


def export_catalog(skills: list[dict[str, Any]], fmt: str = "md") -> str:
    st = stats(skills)
    if fmt == "json":
        return json.dumps({"total_skills": st["total_skills"],
                           "categories": st["categories"],
                           "skills": [{k: s[k] for k in
                                       ("slug", "name", "category", "tags",
                                        "description")} for s in skills]},
                          ensure_ascii=False, indent=1)
    if fmt == "html":
        return render_dashboard(skills)
    lines = [f"# NorthSkills Powerhouse catalog — {st['total_skills']} skills", ""]
    for cat in sorted(st["categories"]):
        lines += [f"## {cat} ({st['categories'][cat]})", ""]
        for s in skills:
            if s["category"] == cat:
                lines.append(f"- `{s['slug']}` — {s['name']}: {s['description']}")
        lines.append("")
    return "\n".join(lines)


def render_dashboard(skills: list[dict[str, Any]]) -> str:
    st = stats(skills)
    cards = "\n".join(
        f'<div class="card"><h3>{html.escape(c)}</h3>'
        f'<p class="num">{n}</p><p>skills</p></div>'
        for c, n in st["categories"].items())
    rows = "\n".join(
        f'<tr data-cat="{html.escape(s["category"])}">'
        f'<td><code>{html.escape(s["slug"])}</code></td>'
        f'<td>{html.escape(s["name"])}</td>'
        f'<td>{html.escape(s["category"])}</td>'
        f'<td>{html.escape(s["description"])}</td></tr>' for s in skills)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NorthSkills Powerhouse — {st['total_skills']} agent skills</title>
<style>
body{{font-family:system-ui,sans-serif;background:#0a1f44;color:#f5f1e6;margin:0;padding:24px}}
h1{{color:#c9a227}} .sub{{opacity:.85}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}}
.card{{background:#10295c;border:1px solid #c9a22755;border-radius:12px;padding:14px}}
.num{{font-size:28px;color:#c9a227;margin:4px 0}} input,select{{padding:10px;border-radius:8px;border:1px solid #c9a227;width:100%;max-width:520px;margin:14px 0}}
table{{width:100%;border-collapse:collapse;background:#0d2653}} td,th{{padding:8px;border-bottom:1px solid #ffffff22;text-align:left;vertical-align:top}}
code{{color:#ffd970}} footer{{opacity:.75;margin-top:20px}}
</style></head><body>
<h1>NorthSkills Powerhouse</h1>
<p class="sub">{st['total_skills']} original, safety-reviewed agent skills across {st['category_count']} categories — by Abu Samet Ibna Haque. Works with Muse and other Agent-Skills-compatible assistants. Not affiliated with Meta.</p>
<div class="grid">{cards}</div>
<input id="q" type="search" placeholder="Search skills, e.g. agent planning, cod, seo" aria-label="Search skills">
<table><thead><tr><th>Slug</th><th>Name</th><th>Category</th><th>Description</th></tr></thead>
<tbody id="rows">{rows}</tbody></table>
<footer>Install any skill: <code>python3 -m northskills_powerhouse install &lt;slug&gt; --target ./my-skills</code></footer>
<script>
const q=document.getElementById('q');const rows=[...document.querySelectorAll('#rows tr')];
q.addEventListener('input',()=>{{const v=q.value.toLowerCase();rows.forEach(r=>r.style.display=r.textContent.toLowerCase().includes(v)?'':'none');}});
</script></body></html>
"""


def scaffold(name: str, category: str, description: str) -> dict[str, Any]:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug:
        raise ValueError("name must contain letters or digits")
    return {"slug": slug, "name": name, "category": category,
            "tags": [category, slug], "trigger": f"Use when the user asks for: {description}",
            "description": description if len(description) >= 40 else description + " — a reusable, guarded workflow with a clear deliverable.",
            "workflow": ["Clarify goal, audience, constraints and deadline.",
                         "Gather only the inputs the task truly needs; mark unknowns.",
                         "Do the core work in small verifiable steps.",
                         "Check the result against the goal and guardrails.",
                         "Deliver with summary, assumptions and next step."],
            "inputs": ["Goal and context", "Files or data the user provides"],
            "outputs": ["The requested deliverable", "Assumptions and next step"],
            "guardrails": ["Never invent facts, prices, dates or credentials.",
                           "Ask before irreversible, paid or public actions."],
            "example_prompt": f"Use the {slug} skill to help me: {description}",
            "safety_status": "draft", "version": "0.1.0"}
