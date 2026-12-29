"""Mirror submitted code into one directory per problem.

Only the destination is written. The source checkout is read, never executed.
The manifest preserves stable folder names and records file provenance.
"""

import argparse
import hashlib
import html
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from urllib.parse import quote


SUPPORTED = {
    ".py", ".cpp", ".cc", ".c", ".cu", ".cuh", ".h", ".hpp", ".sql",
    ".ipynb", ".r", ".jl", ".rs", ".java", ".js", ".ts",
}
SOURCE_URL = "https://github.com/DevAman9/TensorTonic-Solutions"
PROBLEM_URL = "https://www.tensortonic.com/problems/"
VALID_FOLDER = re.compile(r"[a-z0-9][a-z0-9_]*\Z")


def git(source, *args):
    return subprocess.check_output(
        ["git", "-C", str(source), *args], text=True, encoding="utf-8"
    )


def write(path, content):
    if isinstance(content, str):
        content = content.encode("utf-8")
    if path.is_symlink():
        raise ValueError(f"Refusing to replace symlink: {path}")
    if not path.exists() or path.read_bytes() != content:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def replace_section(text, name, content):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Missing or ambiguous markers for {name}")
    head, rest = text.split(start, 1)
    if end not in rest:
        raise ValueError(f"Invalid marker order for {name}")
    _, tail = rest.split(end, 1)
    return head + start + "\n" + content.rstrip() + "\n" + end + tail


def read_titles(source):
    # Titles are bibliographic metadata, not copies of exercise statements.
    readme = source / "README.md"
    if not readme.is_file():
        return {}
    result = {}
    for line in readme.read_text(encoding="utf-8").splitlines():
        match = re.search(
            r"\[([^\]]+)\]\(https://www\.tensortonic\.com/problems/([a-z0-9-]+)[^)]*\)",
            line,
        )
        if match:
            title, slug = match.groups()
            result[slug] = title
    return result


def safe_text(text):
    return html.escape(str(text), quote=False).replace("[", "&#91;").replace("]", "&#93;")


def find_sources(source):
    candidates = {}
    for raw in git(source, "ls-files", "-z").split("\0"):
        if not raw:
            continue
        relative = PurePosixPath(raw)
        # TensorTonic stores code as problem_slug/problem_slug.extension.
        if len(relative.parts) < 2 or raw.startswith("."):
            continue
        slug = relative.parent.name
        ext = relative.suffix.lower()
        if ext not in SUPPORTED or relative.stem != slug:
            continue
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
            continue
        file = source.joinpath(*relative.parts)
        if not file.is_file() or file.is_symlink():
            continue
        candidates.setdefault((slug, ext), []).append(raw)

    chosen = {}
    for (slug, ext), paths in sorted(candidates.items()):
        if len(paths) == 1:
            path = paths[0]
        else:
            # The same exercise may occur in multiple study plans. Retain the
            # newest submitted version for each language.
            def rank(p):
                date = git(source, "log", "-1", "--format=%ct", "--", p).strip()
                return (int(date or 0), p)
            path = max(paths, key=rank)
        chosen.setdefault(slug, {})[ext] = path
    return chosen


def choose_folder(slug, meta, manifest, dest):
    candidate = meta.get("folder", slug.replace("-", "_"))
    if not VALID_FOLDER.fullmatch(candidate):
        raise ValueError(f"Invalid destination folder: {candidate}")
    used = {entry["folder"] for entry in manifest.values()}
    if candidate in used or (dest / candidate).exists():
        candidate += "_" + hashlib.sha256(slug.encode()).hexdigest()[:10]
    if candidate in used or (dest / candidate).exists():
        raise ValueError(f"Destination conflict: {candidate}")
    return candidate


def problem_readme(slug, entry):
    title = safe_text(entry["title"])
    lines = [f"# {title}", ""]
    if entry.get("summary"):
        lines += [safe_text(entry["summary"]), ""]
    lines += ["## Implementation", ""]
    for name, record in sorted(entry["files"].items()):
        link = f"{SOURCE_URL}/blob/main/{quote(record['source'], safe='/')}"
        lines += [f"[{name}]({name}) · [Original submission]({link})", ""]
    lines += ["## Reference", "", f"[TensorTonic problem]({PROBLEM_URL}{slug})"]
    return "\n".join(lines)


CATEGORY_ORDER = (
    "Neural networks and differentiation",
    "Linear algebra",
    "Calculus and optimisation",
    "Numerical methods and preprocessing",
    "Probability and statistics",
    "Classical machine learning",
    "Array and tensor programming",
    "Other implementations",
)


def category_for(slug, config):
    # Explicit metadata wins; prefix rules group new submissions automatically.
    category = config.get(slug, {}).get("category")
    if category in CATEGORY_ORDER:
        return category
    if slug.startswith(("autograd-", "nn-", "dl-", "backprop-", "activation-")):
        return "Neural networks and differentiation"
    if slug.startswith(("la-", "linear-algebra-")):
        return "Linear algebra"
    if slug.startswith(("calculus-", "optimization-", "optimisation-")):
        return "Calculus and optimisation"
    if slug.startswith(("probability-", "prob-", "stats-", "statistics-")):
        return "Probability and statistics"
    if slug.startswith(("ml-", "regression-", "classification-", "clustering-")):
        return "Classical machine learning"
    if slug.startswith(("numpy-", "pytorch-", "tensor-")):
        return "Array and tensor programming"
    return "Other implementations"


def table_text(value):
    return safe_text(value).replace("|", "&#124;").replace("\n", " ")


def render_readme(text, manifest, config):
    count = len(manifest)
    badges = (
        "[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)\n"
        "[![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)](https://numpy.org/)\n"
        "[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)\n"
        "[![Licence: MIT](https://img.shields.io/badge/License-MIT-555555?style=flat-square)](LICENSE)\n"
        f"[![Implementations](https://img.shields.io/badge/implementations-{count}-555555?style=flat-square)](#implementations)\n"
        "[![Sync implementations](https://github.com/DevAman9/machine_learning_problems/actions/workflows/sync.yml/badge.svg?branch=main)](https://github.com/DevAman9/machine_learning_problems/actions/workflows/sync.yml)"
    )
    selected = sorted(
        (e for e in manifest.values() if e.get("featured") is not None),
        key=lambda e: (e["featured"], e["title"].casefold()),
    )
    featured = "\n".join(
        ["| Implementation | Concepts |", "| :--- | :--- |"] +
        [
            f"| [{table_text(e['title'])}]({e['folder']}/) | {table_text(e['summary'])} |"
            for e in selected
        ]
    )
    groups = {category: [] for category in CATEGORY_ORDER}
    for slug, entry in manifest.items():
        groups[category_for(slug, config)].append(entry)
    sections = []
    for category, entries in groups.items():
        if not entries:
            continue
        ordered = sorted(entries, key=lambda e: e["title"].casefold())
        links = "\n".join(
            f"* [{safe_text(e['title'])}]({e['folder']}/)" for e in ordered
        )
        sections.append(f"### {category}\n\n{links}")
    catalogue = "\n\n".join(sections)
    text = replace_section(text, "badges", badges)
    text = replace_section(text, "selected", featured)
    return replace_section(text, "catalogue", catalogue)


def sync(source, dest):
    source, dest = source.resolve(), dest.resolve()
    if source == dest or source in dest.parents or dest in source.parents:
        raise ValueError("Source and destination must be independent checkouts")
    config_dir = dest / ".github" / "sync"
    config = json.loads((config_dir / "catalogue.json").read_text())
    manifest_file = config_dir / "manifest.json"
    manifest = json.loads(manifest_file.read_text()) if manifest_file.exists() else {}
    titles = read_titles(source)
    sources = find_sources(source)
    if not sources:
        raise ValueError("No supported submission files found; nothing changed")

    for slug, versions in sources.items():
        meta = config.get(slug, {})
        if slug not in manifest:
            manifest[slug] = {
                "folder": choose_folder(slug, meta, manifest, dest),
                "files": {},
            }
        entry = manifest[slug]
        folder = entry["folder"]
        if not VALID_FOLDER.fullmatch(folder):
            raise ValueError(f"Invalid manifest folder: {folder}")
        directory = dest / folder
        if directory.is_symlink():
            raise ValueError(f"Refusing destination symlink: {directory}")
        entry["title"] = meta.get("title", titles.get(slug, slug.replace("-", " ").title()))
        entry["summary"] = meta.get("summary", "")
        entry["featured"] = meta.get("featured")
        for ext, relative in versions.items():
            name = "implementation" + ext
            data = (source / relative).read_bytes()
            target = directory / name
            if target.exists() and name not in entry["files"]:
                raise ValueError(f"Unmanaged destination file: {target}")
            write(target, data)
            entry["files"][name] = {
                "source": relative,
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        readme = directory / "README.md"
        body = problem_readme(slug, entry)
        if not readme.exists():
            write(readme, "<!-- problem:start -->\n" + body + "\n<!-- problem:end -->\n")
        else:
            previous = readme.read_text(encoding="utf-8")
            if "<!-- problem:start -->" in previous:
                write(readme, replace_section(previous, "problem", body))
            # A README without our markers belongs to the owner. Leave it alone.

    # Deliberately retain folders for submissions no longer present upstream.
    root = dest / "README.md"
    text = root.read_text(encoding="utf-8")
    write(root, render_readme(text, manifest, config))
    write(manifest_file, json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    print(f"Mirrored {len(sources)} current problems; {len(manifest)} in the catalogue")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    sync(args.source, args.destination)
