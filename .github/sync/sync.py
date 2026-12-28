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
    selected = sorted(
        (e for e in manifest.values() if e.get("featured") is not None),
        key=lambda e: e["featured"],
    )
    featured = "\n\n".join(
        f"**[{safe_text(e['title'])}]({e['folder']}/)**\n\n{safe_text(e['summary'])}"
        for e in selected
    )
    ordered = sorted(manifest.values(), key=lambda e: e["title"].casefold())
    catalogue = f"**{len(ordered)} implementations**\n\n" + "\n".join(
        f"{i}. [{safe_text(e['title'])}]({e['folder']}/)"
        for i, e in enumerate(ordered, 1)
    )
    root = dest / "README.md"
    text = root.read_text(encoding="utf-8")
    text = replace_section(text, "selected", featured)
    text = replace_section(text, "catalogue", catalogue)
    write(root, text)
    write(manifest_file, json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    print(f"Mirrored {len(sources)} current problems; {len(ordered)} in the catalogue")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    sync(args.source, args.destination)
