"""Print an HTML file to PDF with headless Chromium (Playwright)."""
import pathlib
import sys

from playwright.sync_api import sync_playwright


def html_to_pdf(html_path, pdf_path, chrome=None, scale=0.72):
    url = pathlib.Path(html_path).resolve().as_uri()
    with sync_playwright() as p:
        kw = {'executable_path': chrome} if chrome else {}
        b = p.chromium.launch(args=['--no-sandbox', '--allow-file-access-from-files'], **kw)
        pg = b.new_page(viewport={'width': 1100, 'height': 1400})
        pg.goto(url, wait_until='load')
        pg.emulate_media(media='print')
        pg.pdf(path=pdf_path, format='Letter', print_background=True, scale=scale,
               margin={'top': '14mm', 'bottom': '14mm', 'left': '12mm', 'right': '12mm'})
        b.close()


if __name__ == '__main__':
    html_to_pdf(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
