"""Minimal, dependency-free Markdown-to-HTML converter for MCPIdhall guides."""

from __future__ import annotations

import html
import re
import unicodedata

GITHUB_BLOB_BASE = "https://github.com/smilebob/MCPIdhall/blob/main"

# Rewrite relative Markdown doc links to live GitHub Pages routes or GitHub blob URLs.
DOC_LINK_REWRITES: dict[str, dict[str, str]] = {
    "en": {
        "USER_GUIDE.md": "/guides/user-guide/",
        "docs/USER_GUIDE.md": "/guides/user-guide/",
        "GUIDE_UTILISATEUR.md": "/fr/guides/guide-utilisateur/",
        "docs/GUIDE_UTILISATEUR.md": "/fr/guides/guide-utilisateur/",
        "DOCKER_PORTAINER_GUIDE.md": "/guides/docker-portainer/",
        "docs/DOCKER_PORTAINER_GUIDE.md": "/guides/docker-portainer/",
        "GUIDE_DOCKER_PORTAINER.md": "/fr/guides/docker-portainer/",
        "docs/GUIDE_DOCKER_PORTAINER.md": "/fr/guides/docker-portainer/",
        "IT_SECURITY_BRIEF.md": "/guides/it-security/",
        "docs/IT_SECURITY_BRIEF.md": "/guides/it-security/",
        "DSI_SECURITY_BRIEF.md": "/fr/guides/securite-dsi/",
        "docs/DSI_SECURITY_BRIEF.md": "/fr/guides/securite-dsi/",
        "openapi.json": "/openapi.json",
        "docs/openapi.json": "/openapi.json",
        "../README.md": f"{GITHUB_BLOB_BASE}/README.md",
        "../README.fr.md": f"{GITHUB_BLOB_BASE}/README.fr.md",
        "README.md": "/",
        "README.fr.md": "/fr/",
        "ANTIGRAVITY_SETUP_PROMPT.md": f"{GITHUB_BLOB_BASE}/docs/ANTIGRAVITY_SETUP_PROMPT.md",
        "docs/ANTIGRAVITY_SETUP_PROMPT.md": f"{GITHUB_BLOB_BASE}/docs/ANTIGRAVITY_SETUP_PROMPT.md",
        "IDHALL_API_SYNTHESE.md": "/api/",
        "docs/IDHALL_API_SYNTHESE.md": "/api/",
        "SECURITY.md": f"{GITHUB_BLOB_BASE}/SECURITY.md",
        "../SECURITY.md": f"{GITHUB_BLOB_BASE}/SECURITY.md",
        "CHANGELOG.md": f"{GITHUB_BLOB_BASE}/CHANGELOG.md",
        "../CHANGELOG.md": f"{GITHUB_BLOB_BASE}/CHANGELOG.md",
        "CONTRIBUTING.md": f"{GITHUB_BLOB_BASE}/CONTRIBUTING.md",
        "../CONTRIBUTING.md": f"{GITHUB_BLOB_BASE}/CONTRIBUTING.md",
        "LICENSE": f"{GITHUB_BLOB_BASE}/LICENSE",
        "../LICENSE": f"{GITHUB_BLOB_BASE}/LICENSE",
        "../skills/idhall/SKILL.md": f"{GITHUB_BLOB_BASE}/skills/idhall/SKILL.md",
        "skills/idhall/SKILL.md": f"{GITHUB_BLOB_BASE}/skills/idhall/SKILL.md",
        "../.env.docker.example": f"{GITHUB_BLOB_BASE}/.env.docker.example",
        "../docker-compose.yml": f"{GITHUB_BLOB_BASE}/docker-compose.yml",
        "../server.json": f"{GITHUB_BLOB_BASE}/server.json",
        "../llms.txt": "/llms.txt",
        "../EGM.md": f"{GITHUB_BLOB_BASE}/EGM.md",
    },
    "fr": {
        "USER_GUIDE.md": "/guides/user-guide/",
        "docs/USER_GUIDE.md": "/guides/user-guide/",
        "GUIDE_UTILISATEUR.md": "/fr/guides/guide-utilisateur/",
        "docs/GUIDE_UTILISATEUR.md": "/fr/guides/guide-utilisateur/",
        "DOCKER_PORTAINER_GUIDE.md": "/guides/docker-portainer/",
        "docs/DOCKER_PORTAINER_GUIDE.md": "/guides/docker-portainer/",
        "GUIDE_DOCKER_PORTAINER.md": "/fr/guides/docker-portainer/",
        "docs/GUIDE_DOCKER_PORTAINER.md": "/fr/guides/docker-portainer/",
        "IT_SECURITY_BRIEF.md": "/guides/it-security/",
        "docs/IT_SECURITY_BRIEF.md": "/guides/it-security/",
        "DSI_SECURITY_BRIEF.md": "/fr/guides/securite-dsi/",
        "docs/DSI_SECURITY_BRIEF.md": "/fr/guides/securite-dsi/",
        "openapi.json": "/openapi.json",
        "docs/openapi.json": "/openapi.json",
        "../README.md": f"{GITHUB_BLOB_BASE}/README.md",
        "../README.fr.md": f"{GITHUB_BLOB_BASE}/README.fr.md",
        "README.md": "/",
        "README.fr.md": "/fr/",
        "ANTIGRAVITY_SETUP_PROMPT.md": f"{GITHUB_BLOB_BASE}/docs/ANTIGRAVITY_SETUP_PROMPT.md",
        "docs/ANTIGRAVITY_SETUP_PROMPT.md": f"{GITHUB_BLOB_BASE}/docs/ANTIGRAVITY_SETUP_PROMPT.md",
        "IDHALL_API_SYNTHESE.md": "/fr/api/",
        "docs/IDHALL_API_SYNTHESE.md": "/fr/api/",
        "SECURITY.md": f"{GITHUB_BLOB_BASE}/SECURITY.md",
        "../SECURITY.md": f"{GITHUB_BLOB_BASE}/SECURITY.md",
        "CHANGELOG.md": f"{GITHUB_BLOB_BASE}/CHANGELOG.md",
        "../CHANGELOG.md": f"{GITHUB_BLOB_BASE}/CHANGELOG.md",
        "CONTRIBUTING.md": f"{GITHUB_BLOB_BASE}/CONTRIBUTING.md",
        "../CONTRIBUTING.md": f"{GITHUB_BLOB_BASE}/CONTRIBUTING.md",
        "LICENSE": f"{GITHUB_BLOB_BASE}/LICENSE",
        "../LICENSE": f"{GITHUB_BLOB_BASE}/LICENSE",
        "../skills/idhall/SKILL.md": f"{GITHUB_BLOB_BASE}/skills/idhall/SKILL.md",
        "skills/idhall/SKILL.md": f"{GITHUB_BLOB_BASE}/skills/idhall/SKILL.md",
        "../.env.docker.example": f"{GITHUB_BLOB_BASE}/.env.docker.example",
        "../docker-compose.yml": f"{GITHUB_BLOB_BASE}/docker-compose.yml",
        "../server.json": f"{GITHUB_BLOB_BASE}/server.json",
        "../llms.txt": "/llms.txt",
        "../EGM.md": f"{GITHUB_BLOB_BASE}/EGM.md",
    },
}

_HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
_TABLE_SEP_RE = re.compile(r"^\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?$")
_UL_RE = re.compile(r"^\s*[-*]\s+(.*)$")
_OL_RE = re.compile(r"^\s*\d+\.\s+(.*)$")
_FENCE_RE = re.compile(r"^```([A-Za-z0-9_+-]*)\s*$")
_TOKEN_RE = re.compile(
    r"(`[^`]+`)"
    r"|(\[[^\]]+\]\([^)\s]+\))"
    r"|(\*\*[^*]+\*\*)"
    r"|(\*[^*\n]+\*)"
)


def slugify(text: str) -> str:
    """Create a URL-safe heading anchor matching GitHub-style IDs."""
    plain = re.sub(r"`([^`]*)`", r"\1", text)
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain)
    plain = unicodedata.normalize("NFKD", plain)
    plain = "".join(ch for ch in plain if not unicodedata.combining(ch))
    plain = plain.lower()
    plain = re.sub(r"[^a-z0-9\s\-]", "", plain)
    plain = re.sub(r"\s+", "-", plain.strip())
    plain = re.sub(r"-+", "-", plain)
    return plain or "section"


def _rewrite_link(raw_href: str, lang: str, base_path: str) -> str:
    href = raw_href.strip()
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return href
    path_part, sep, frag = href.partition("#")
    rewrites = DOC_LINK_REWRITES.get(lang, DOC_LINK_REWRITES["en"])
    if path_part in rewrites:
        target = rewrites[path_part]
        if target.startswith("/"):
            return f"{base_path}{target}" + (f"#{frag}" if sep else "")
        return target + (f"#{frag}" if sep else "")
    normalized = path_part.removeprefix("./")
    if normalized in rewrites:
        target = rewrites[normalized]
        if target.startswith("/"):
            return f"{base_path}{target}" + (f"#{frag}" if sep else "")
        return target + (f"#{frag}" if sep else "")
    clean = path_part.lstrip("./")
    if clean.startswith("../"):
        clean = clean[3:]
    else:
        clean = f"docs/{clean}" if clean else ""
    return f"{GITHUB_BLOB_BASE}/{clean}" + (f"#{frag}" if sep else "")


def render_inline(text: str, lang: str, base_path: str) -> str:
    """Render inline Markdown (code, links, bold, italic) safely to HTML."""
    out: list[str] = []
    pos = 0
    for match in _TOKEN_RE.finditer(text):
        out.append(html.escape(text[pos : match.start()]))
        code, link, bold, italic = match.groups()
        if code:
            out.append(f"<code>{html.escape(code[1:-1])}</code>")
        elif link:
            label_end = link.index("](")
            label = link[1:label_end]
            href = link[label_end + 2 : -1]
            resolved = _rewrite_link(href, lang, base_path)
            ext_attrs = ' target="_blank" rel="noopener"' if resolved.startswith("https://github.com/") else ""
            rendered_label = render_inline(label, lang, base_path)
            out.append(f'<a href="{html.escape(resolved, quote=True)}"{ext_attrs}>{rendered_label}</a>')
        elif bold:
            out.append(f"<strong>{render_inline(bold[2:-2], lang, base_path)}</strong>")
        elif italic:
            out.append(f"<em>{render_inline(italic[1:-1], lang, base_path)}</em>")
        pos = match.end()
    out.append(html.escape(text[pos:]))
    return "".join(out)


def _split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", stripped)]


def render_markdown(md_text: str, *, lang: str = "en", base_path: str = "", skip_first_h1: bool = True) -> str:
    """Convert a subset of GitHub-Flavored Markdown to clean semantic HTML."""
    lines = md_text.splitlines()
    blocks: list[str] = []
    i = 0
    skipped_h1 = False
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        fence = _FENCE_RE.match(stripped)
        if fence:
            fence_lang = fence.group(1).lower()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_html = html.escape("\n".join(code_lines))
            if fence_lang == "mermaid":
                blocks.append(f'<pre class="mermaid-diagram"><code>{code_html}</code></pre>')
            else:
                cls = f' class="language-{html.escape(fence_lang)}"' if fence_lang else ""
                blocks.append(f"<pre><code{cls}>{code_html}</code></pre>")
            continue

        if stripped in {"---", "***", "___"}:
            blocks.append("<hr>")
            i += 1
            continue

        hm = _HEADING_RE.match(line)
        if hm:
            level = len(hm.group(1))
            raw_title = hm.group(2).strip()
            if level == 1 and skip_first_h1 and not skipped_h1:
                skipped_h1 = True
                i += 1
                continue
            anchor = slugify(raw_title)
            inner = render_inline(raw_title, lang, base_path)
            blocks.append(f'<h{level} id="{anchor}">{inner}</h{level}>')
            i += 1
            continue

        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            inner_html = "<br>".join(render_inline(ql, lang, base_path) for ql in quote_lines if ql)
            if inner_html:
                blocks.append(f'<blockquote class="callout">{inner_html}</blockquote>')
            continue

        if "|" in stripped and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1].strip()):
            headers = _split_table_row(lines[i])
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{render_inline(h, lang, base_path)}</th>" for h in headers)
            body_rows: list[str] = []
            for row in rows:
                cells = "".join(f"<td>{render_inline(c, lang, base_path)}</td>" for c in row)
                body_rows.append(f"<tr>{cells}</tr>")
            blocks.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead>'
                f"<tbody>{''.join(body_rows)}</tbody></table></div>"
            )
            continue

        if _UL_RE.match(line):
            items: list[str] = []
            while i < n:
                ulm = _UL_RE.match(lines[i])
                if not ulm:
                    break
                items.append(f"<li>{render_inline(ulm.group(1), lang, base_path)}</li>")
                i += 1
            blocks.append(f"<ul>{''.join(items)}</ul>")
            continue

        if _OL_RE.match(line):
            items = []
            while i < n:
                olm = _OL_RE.match(lines[i])
                if not olm:
                    break
                items.append(f"<li>{render_inline(olm.group(1), lang, base_path)}</li>")
                i += 1
            blocks.append(f"<ol>{''.join(items)}</ol>")
            continue

        para_lines: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">", "```", "---", "***"))
                or _UL_RE.match(lines[i])
                or _OL_RE.match(lines[i])
                or ("|" in nxt and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1].strip()))
            ):
                break
            para_lines.append(nxt)
            i += 1
        blocks.append(f"<p>{render_inline(' '.join(para_lines), lang, base_path)}</p>")

    return "\n".join(blocks)
