#!/usr/bin/env python3
"""llms-txt-gen — Zero-dependency llms.txt & AEO (AI Search Optimization) Generator, Validator & stdio MCP Server."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

VERSION = "0.1.0"


def _strip_html(raw: str) -> tuple[str, str, str]:
    m_title = re.search(r"<title[^>]*>(.*?)</title>", raw, re.I | re.S)
    title = html.unescape(re.sub(r"\s+", " ", m_title.group(1)).strip()) if m_title else ""
    m_desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', raw, re.I)
    if not m_desc:
        m_desc = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']description["\']', raw, re.I)
    desc = html.unescape(m_desc.group(1).strip()) if m_desc else ""
    cleaned = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", raw, flags=re.I | re.S)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html.unescape(re.sub(r"\s+", " ", cleaned).strip())
    return title, desc, cleaned


def _fetch(url: str, timeout: float = 12.0) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": f"llms-txt-gen/{VERSION}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", errors="ignore")
    except Exception:
        return 0, ""


def aeo_audit(base_url: str) -> dict[str, Any]:
    base = base_url.rstrip("/")
    st_home, home_html = _fetch(base + "/")
    st_llms, llms_txt = _fetch(base + "/llms.txt")
    st_robots, robots_txt = _fetch(base + "/robots.txt")
    st_sitemap, sitemap_xml = _fetch(base + "/sitemap.xml")

    title, desc, body = _strip_html(home_html) if home_html else ("", "", "")
    has_jsonld = bool(re.search(r'application/ld\+json', home_html or "", re.I))
    has_h1 = bool(re.search(r"<h1[\s>]", home_html or "", re.I))
    has_og = bool(re.search(r'property=["\']og:title["\']', home_html or "", re.I))
    llms_valid = st_llms == 200 and llms_txt.lstrip().startswith("# ") and len(llms_txt.strip()) >= 80

    checks = {
        "homepage_200": st_home == 200,
        "has_title": bool(title),
        "has_meta_description": bool(desc),
        "has_h1": has_h1,
        "has_json_ld": has_jsonld,
        "has_open_graph": has_og,
        "has_robots_txt": st_robots == 200,
        "has_sitemap_xml": st_sitemap == 200 and "<urlset" in (sitemap_xml or ""),
        "has_valid_llms_txt": llms_valid,
    }
    weights = {
        "homepage_200": 10, "has_title": 10, "has_meta_description": 10, "has_h1": 8,
        "has_json_ld": 15, "has_open_graph": 7, "has_robots_txt": 10,
        "has_sitemap_xml": 10, "has_valid_llms_txt": 20,
    }
    score = sum(w for k, w in weights.items() if checks[k])
    return {
        "url": base,
        "aeo_score": score,
        "title": title,
        "description": desc,
        "checks": checks,
        "missing": [k for k, v in checks.items() if not v],
        "llms_txt_chars": len(llms_txt) if st_llms == 200 else 0,
    }


def generate_from_dir(docs_dir: str, site_name: str, base_url: str, summary: str = "") -> str:
    root = Path(docs_dir).resolve()
    base = base_url.rstrip("/")
    lines = [f"# {site_name}", ""]
    if summary:
        lines += [f"> {summary}", ""]
    lines += ["## Documentation", ""]
    files = sorted(
        [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".html", ".htm"} and not any(x in p.parts for x in {".git", "node_modules"})]
    )
    for p in files[:100]:
        rel = p.relative_to(root).as_posix()
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if p.suffix.lower() == ".md":
            m = re.search(r"^#\s+(.+)$", txt, re.M)
            t = m.group(1).strip() if m else p.stem
            first_line = next((l.strip() for l in txt.splitlines() if l.strip() and not l.strip().startswith("#")), "")
        else:
            t, d, _ = _strip_html(txt)
            t = t or p.stem
            first_line = d
        link = f"{base}/{rel}"
        desc_part = f": {first_line[:140]}" if first_line else ""
        lines.append(f"- [{t}]({link}){desc_part}")
    return "\n".join(lines).rstrip() + "\n"


def validate_llms_txt(content: str) -> dict[str, Any]:
    lines = [l for l in content.splitlines() if l.strip()]
    has_h1 = bool(lines and lines[0].startswith("# "))
    has_h2 = any(l.startswith("## ") for l in lines)
    links = re.findall(r"\[[^\]]+\]\((https?://[^)]+)\)", content)
    issues = []
    if not has_h1:
        issues.append("First non-empty line must be an H1 ('# Site Name')")
    if not has_h2:
        issues.append("Include at least one H2 section ('## Docs')")
    if not links:
        issues.append("Include at least one markdown link '- [Title](https://...)'")
    return {
        "valid": len(issues) == 0,
        "chars": len(content),
        "link_count": len(links),
        "issues": issues,
    }


def serve_mcp() -> None:
    tools = [
        {
            "name": "aeo_audit_url",
            "description": "Audit a live website URL for AEO (AI Search Optimization) readiness: llms.txt, JSON-LD, sitemap.xml, robots.txt, and metadata (0-100 score).",
            "inputSchema": {
                "type": "object",
                "properties": {"url": {"type": "string"}},
                "required": ["url"],
            },
        },
        {
            "name": "llms_txt_generate",
            "description": "Generate a spec-compliant llms.txt from a local documentation directory.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "docs_dir": {"type": "string"},
                    "site_name": {"type": "string"},
                    "base_url": {"type": "string"},
                    "summary": {"type": "string", "default": ""},
                },
                "required": ["docs_dir", "site_name", "base_url"],
            },
        },
        {
            "name": "llms_txt_validate",
            "description": "Validate llms.txt markdown text against the llms.txt specification.",
            "inputSchema": {
                "type": "object",
                "properties": {"content": {"type": "string"}},
                "required": ["content"],
            },
        },
    ]
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except Exception:
            continue
        mid = msg.get("id")
        method = msg.get("method")
        params = msg.get("params") or {}
        if method == "initialize":
            res = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "llms-txt-gen", "version": VERSION}}
        elif method == "tools/list":
            res = {"tools": tools}
        elif method == "tools/call":
            name = params.get("name")
            args = params.get("arguments") or {}
            if name == "aeo_audit_url":
                out = aeo_audit(args["url"])
            elif name == "llms_txt_generate":
                out = {"llms_txt": generate_from_dir(args["docs_dir"], args["site_name"], args["base_url"], args.get("summary", ""))}
            elif name == "llms_txt_validate":
                out = validate_llms_txt(args["content"])
            else:
                out = {"error": f"unknown tool: {name}"}
            res = {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]}
        else:
            if mid is None:
                continue
            res = {}
        if mid is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": res}) + "\n")
            sys.stdout.flush()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="llms-txt-gen", description="llms.txt & AEO Readiness Generator/Validator CLI & MCP Server.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("aeo-score", help="Audit a live website URL for AEO & llms.txt readiness (0-100)")
    p1.add_argument("url")

    p2 = sub.add_parser("generate", help="Generate llms.txt from a local docs folder")
    p2.add_argument("docs_dir")
    p2.add_argument("--site-name", required=True)
    p2.add_argument("--base-url", required=True)
    p2.add_argument("--summary", default="")
    p2.add_argument("--output", default="")

    p3 = sub.add_parser("validate", help="Validate an llms.txt file")
    p3.add_argument("path")

    sub.add_parser("mcp", help="Run llms-txt-gen as a stdio MCP server")
    args = ap.parse_args(argv)

    if args.cmd == "mcp":
        serve_mcp()
        return 0
    if args.cmd == "aeo-score":
        res = aeo_audit(args.url)
        print(json.dumps(res, indent=2))
        return 0
    if args.cmd == "generate":
        txt = generate_from_dir(args.docs_dir, args.site_name, args.base_url, args.summary)
        if args.output:
            Path(args.output).write_text(txt, encoding="utf-8")
            print(json.dumps({"written": args.output, "chars": len(txt)}))
        else:
            print(txt)
        return 0
    if args.cmd == "validate":
        res = validate_llms_txt(Path(args.path).read_text(encoding="utf-8"))
        print(json.dumps(res, indent=2))
        return 0 if res["valid"] else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
