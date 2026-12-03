#!/usr/bin/env python3
"""Play the prototype's demo and screenshot each step marker.

Usage: python3 check.py <prototype.html> <out-dir> step1 step2 ...
The page sets document.body.dataset.step via mark('<name>') at each moment.
"""
import asyncio
import pathlib
import sys

from playwright.async_api import async_playwright


async def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    src, out, steps = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]), sys.argv[3:]
    out.mkdir(parents=True, exist_ok=True)
    wrap = out / '_preview.html'
    wrap.write_text('<!doctype html><html><head><meta charset="utf-8">'
                    '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'
                    + src.read_text() + '</body></html>')
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 520, 'height': 1000})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        await page.goto(wrap.as_uri())
        await page.wait_for_timeout(800)
        await page.click('#play')
        for step in steps:
            await page.wait_for_function(f"document.body.dataset.step === {step!r}", timeout=60000)
            await page.wait_for_timeout(500)
            await page.screenshot(path=str(out / f'{step}.png'))
            print('shot', step)
        await browser.close()
    print('page errors:', errors or 'none')


if __name__ == '__main__':
    asyncio.run(main())
