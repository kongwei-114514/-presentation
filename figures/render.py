#!/usr/bin/env python3
"""Render HTML diagram files to crisp high-DPI PNG using Playwright Chromium."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright


def render_html(html_path: Path, out_png: Path, scale: int = 3):
    url = html_path.resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=scale)
        page.goto(url, wait_until="networkidle")
        dims = page.evaluate("""() => {
            const el = document.querySelector('.canvas') || document.body;
            const r = el.getBoundingClientRect();
            return { width: Math.ceil(r.width), height: Math.ceil(r.height) };
        }""")
        page.set_viewport_size(dims)
        page.screenshot(path=str(out_png), full_page=False)
        browser.close()
    print(f"Rendered {out_png} ({dims['width']*scale}x{dims['height']*scale}px)")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "web-architecture-flow.html"
    out = target.with_suffix(".png")
    render_html(target, out)
