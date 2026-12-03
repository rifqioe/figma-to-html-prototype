#!/usr/bin/env python3
"""Inline {{name.ext}} placeholders in an HTML template as base64 data URIs.

Usage: python3 inline.py <template.html> <asset-dir> <out.html>
"""
import base64
import pathlib
import re
import sys

MIME = {
    'webp': 'image/webp', 'png': 'image/png', 'jpg': 'image/jpeg',
    'jpeg': 'image/jpeg', 'svg': 'image/svg+xml', 'gif': 'image/gif',
}


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    tpl, assets, out = map(pathlib.Path, sys.argv[1:4])
    html = tpl.read_text()

    def rep(m: re.Match) -> str:
        name = m.group(1)
        ext = name.rsplit('.', 1)[-1].lower()
        data = base64.b64encode((assets / name).read_bytes()).decode()
        return f"data:{MIME[ext]};base64,{data}"

    html = re.sub(r"\{\{([\w.-]+\.(?:webp|png|jpe?g|svg|gif))\}\}", rep, html)
    out.write_text(html)
    left = len(re.findall(r"\{\{", html))
    print(f"{len(html)} bytes; leftover placeholders: {left}")


if __name__ == '__main__':
    main()
