#!/usr/bin/env python3
"""Capture the live FastAPI docs, falling back to a view of its actual OpenAPI schema."""
from __future__ import annotations

import html
import json
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

from playwright.sync_api import sync_playwright


def method_color(method: str) -> str:
    return {
        "GET": "#2563eb",
        "POST": "#059669",
        "PUT": "#d97706",
        "PATCH": "#7c3aed",
        "DELETE": "#dc2626",
    }.get(method.upper(), "#475569")


def openapi_reference(schema: dict) -> str:
    paths = schema.get("paths", {})
    grouped: dict[str, list[tuple[str, dict]]] = defaultdict(list)
    for path, methods in sorted(paths.items()):
        for method, operation in sorted(methods.items()):
            if method.lower() not in {"get", "post", "put", "patch", "delete", "options", "head"}:
                continue
            tags = operation.get("tags") or ["Other"]
            grouped[tags[0]].append((method.upper(), {"path": path, **operation}))

    cards = []
    for tag, operations in sorted(grouped.items()):
        rows = []
        for method, op in operations:
            summary = html.escape(op.get("summary") or op.get("operationId") or "Endpoint")
            description = html.escape((op.get("description") or "").strip())
            route = html.escape(op["path"])
            color = method_color(method)
            rows.append(
                f'<article class="endpoint">'
                f'<span class="method" style="background:{color}">{method}</span>'
                f'<div class="endpoint-main"><div class="route">{route}</div>'
                f'<div class="summary">{summary}</div>'
                f'<div class="description">{description}</div></div></article>'
            )
        cards.append(
            f'<section class="group"><h2>{html.escape(tag)}'
            f'<span>{len(operations)} operations</span></h2>{"".join(rows)}</section>'
        )

    info = schema.get("info", {})
    title = html.escape(info.get("title") or "API Reference")
    version = html.escape(info.get("version") or "Unversioned")
    description = html.escape(info.get("description") or "")
    count = sum(len(items) for items in grouped.values())

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} API</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f6fb;color:#172033;font-family:Inter,ui-sans-serif,system-ui,-apple-system,sans-serif}}
.topbar{{background:#101c31;color:#fff;padding:26px 46px;border-bottom:4px solid #26a69a}}
.top-inner{{max-width:1420px;margin:auto}}.eyebrow{{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:#a9c7df;font-weight:700}}
h1{{font-size:32px;margin:9px 0 5px}}.sub{{color:#c7d6e5;font-size:14px;max-width:900px}}
.meta{{display:flex;gap:10px;margin-top:18px}}.pill{{border:1px solid #526780;border-radius:20px;padding:6px 12px;font-size:12px;color:#e5edf5}}
main{{max-width:1420px;margin:26px auto;padding:0 46px 50px}}
.section-label{{font-size:12px;text-transform:uppercase;letter-spacing:.12em;color:#61748b;font-weight:700;margin:25px 0 12px}}
.group{{background:white;border:1px solid #dce4ed;border-radius:12px;margin:14px 0 20px;padding:18px 20px;box-shadow:0 2px 8px #0f172a08}}
.group h2{{font-size:17px;margin:0 0 14px;display:flex;align-items:center;justify-content:space-between}}
.group h2 span{{font-size:11px;font-weight:500;color:#718096;background:#f1f5f9;border-radius:14px;padding:5px 9px}}
.endpoint{{display:flex;align-items:flex-start;gap:15px;padding:12px 0;border-top:1px solid #edf1f5}}
.method{{color:white;border-radius:5px;padding:5px 8px;font:700 11px ui-monospace,monospace;min-width:66px;text-align:center}}
.endpoint-main{{min-width:0}}.route{{font:600 14px ui-monospace,SFMono-Regular,monospace;color:#172033}}
.summary{{font-size:13px;color:#334155;margin-top:4px}}.description{{font-size:11px;color:#64748b;margin-top:3px;max-width:1000px}}
.footer{{font-size:11px;color:#8290a2;margin:24px 2px}}
</style></head><body>
<header class="topbar"><div class="top-inner"><div class="eyebrow">Live backend schema · OpenAPI</div>
<h1>{title}</h1><div class="sub">{description}</div>
<div class="meta"><span class="pill">Version {version}</span><span class="pill">{count} operations</span><span class="pill">{len(grouped)} groups</span></div>
</div></header><main><div class="section-label">Endpoint catalogue</div>{"".join(cards)}
<div class="footer">Generated from the running backend's /openapi.json response during the README screenshot job. This view documents the API schema; it is not the React frontend.</div>
</main></body></html>"""


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: capture_page.py BASE_URL OUTPUT_PNG")
    base_url, output = sys.argv[1:]
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)

    request = urllib.request.Request(
        base_url.rstrip("/") + "/openapi.json",
        headers={"User-Agent": "allml-readme-screenshot"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        schema = json.loads(response.read().decode("utf-8"))

    if not schema.get("paths"):
        raise RuntimeError("Live OpenAPI response contains no paths")

    page_html = openapi_reference(schema)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1600, "height": 1200},
            device_scale_factor=1,
        )
        page.set_content(page_html, wait_until="load")
        page.screenshot(path=str(target), full_page=True, animations="disabled")
        browser.close()


if __name__ == "__main__":
    main()
