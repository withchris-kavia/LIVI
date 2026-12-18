#!/usr/bin/env python3
"""Build an offline ZIP export without modifying the source documentation."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import posixpath
import re
import zipfile
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

import markdown

BASE = Path(__file__).resolve().parents[1]
STYLE = """
body{font:16px/1.65 system-ui,sans-serif;color:#182536;background:#f5f7fb;
max-width:1100px;margin:auto;padding:32px}main{background:white;padding:32px;
border-radius:12px}a{color:#1557a5}pre{background:#edf1f6;padding:16px;
overflow:auto}code{font-family:monospace}table{border-collapse:collapse;
display:block;overflow:auto}td,th{border:1px solid #ccd3dd;padding:8px}
img{max-width:100%}nav,.notice{padding:16px;background:#eaf0f8;
margin-bottom:24px}h1,h2,h3{line-height:1.3}li{margin:6px 0}
"""


def page(title: str, body: str) -> bytes:
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{html.escape(title)}</title><style>{STYLE}</style>"
        f"</head><body><main>{body}</main></body></html>"
    ).encode()


def build(output: Path) -> None:
    source = BASE / "kavia-docs"
    paths = sorted(p for p in source.rglob("*") if p.is_file())
    if not paths:
        raise ValueError("No documentation files found")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Symlinks are not supported in documentation exports")
    originals = {p.relative_to(source).as_posix(): p.read_bytes() for p in paths}
    rendered = {
        name: "pages/" + name + ".html"
        for name in originals if Path(name).suffix.lower() in {".md", ".json"}
    }
    entries = {"kavia-docs/" + name: data for name, data in originals.items()}
    missing = set()
    groups: dict[str, list[str]] = {}
    for name, target in rendered.items():
        text = originals[name].decode("utf-8")
        title_match = re.search(r"^#\s+(.+)$", text, re.M)
        title = title_match.group(1) if title_match else Path(name).stem
        if name.endswith(".md"):
            body = markdown.markdown(
                text, extensions=["tables", "fenced_code", "toc", "sane_lists"]
            )
        else:
            body = f"<h1>{html.escape(title)}</h1><pre>{html.escape(text)}</pre>"
        unresolved = set()

        def rewrite(match: re.Match) -> str:
            attr, raw = match.group(1), html.unescape(match.group(2))
            url = urlsplit(raw)
            if url.scheme or url.netloc or not url.path:
                return match.group(0)
            resolved = posixpath.normpath(
                posixpath.join(posixpath.dirname(name), unquote(url.path))
            )
            dest = rendered.get(resolved)
            if dest is None and resolved in originals:
                dest = "kavia-docs/" + resolved
            if dest is None:
                unresolved.add(raw)
                missing.add((name, raw))
                if attr == "src":
                    return 'alt="Image not included: ' + html.escape(raw, quote=True) + '"'
                return 'href="#unavailable-references"'
            relative = posixpath.relpath(dest, posixpath.dirname(target))
            return f'{attr}="{html.escape(urlunsplit(("", "", quote(relative), url.query, url.fragment)), quote=True)}"'

        body = re.sub(r'\b(href|src)="([^"]*)"', rewrite, body)
        home = posixpath.relpath("index.html", posixpath.dirname(target))
        original = posixpath.relpath("kavia-docs/" + name, posixpath.dirname(target))
        nav = (
            f'<nav><a href="{quote(home)}">Documentation index</a> · '
            f'<a href="{quote(original)}">Original source</a></nav>'
        )
        if "```mermaid" in text:
            nav += '<p class="notice">Diagrams are shown as Mermaid source text for offline portability.</p>'
        if unresolved:
            body += (
                '<section id="unavailable-references"><h2>References outside this export</h2>'
                '<p>These source references are not included in kavia-docs. '
                'Consult the original repository for these files.</p><ul>'
                + "".join(f"<li><code>{html.escape(x)}</code></li>" for x in sorted(unresolved))
                + "</ul></section>"
            )
        entries[target] = page(title, nav + body)
        group = str(Path(name).parent)
        groups.setdefault(group, []).append(
            f'<li><a href="{quote(target)}">{html.escape(title)}</a> '
            f'<small>({html.escape(Path(name).name)})</small></li>'
        )

    body = (
        "<h1>LIVI documentation</h1>"
        '<p class="notice">Extract the entire ZIP, then open this index.html in a browser. '
        "No server or internet connection is required for document browsing. "
        "External website links still require internet access.</p>"
        f"<p>Includes all {len(originals)} original files and {len(rendered)} "
        "browser-readable pages. Mermaid diagrams are available as source text. "
        "References outside kavia-docs are identified on each affected page.</p>"
    )
    for group, links in sorted(groups.items()):
        body += f"<h2>{html.escape(group)}</h2><ul>{''.join(links)}</ul>"
    body += '<p><a href="manifest.json">Source integrity manifest</a></p>'
    entries["index.html"] = page("LIVI documentation", body)
    entries["manifest.json"] = json.dumps(
        {"source_files": {
            name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            for name, data in originals.items()
        }, "unavailable_reference_count": len(missing)},
        indent=2,
    ).encode()
    # Write only the requested binary artifact; no extracted staging tree is needed.
    if not output.parent.is_dir():
        raise ValueError("Output directory must already exist")
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(entries.items()):
            archive.writestr(name, data)
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == set(entries)
        for name, data in originals.items():
            assert archive.read("kavia-docs/" + name) == data
    print(f"Created {output}: {output.stat().st_size:,} bytes")
    print(f"Verified {len(originals)} originals, {len(rendered)} HTML pages; "
          f"{len(missing)} out-of-scope references marked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=BASE / "kavia-docs-email.zip")
    build(parser.parse_args().output.resolve())
