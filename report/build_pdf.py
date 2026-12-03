from pathlib import Path

from playwright.sync_api import sync_playwright


REPORT_DIR = Path(__file__).resolve().parent
HTML_PATH = REPORT_DIR / "report.html"
PDF_PATH = REPORT_DIR / "Final_Report.pdf"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.goto(HTML_PATH.as_uri(), wait_until="networkidle")
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        page.pdf(
            path=str(PDF_PATH),
            format="Letter",
            print_background=True,
            display_header_footer=True,
            header_template="<span></span>",
            footer_template=(
                '<div style="width:100%; font-size:8px; color:#66717b; '
                'text-align:center; font-family:Arial, sans-serif;">'
                '<span class="pageNumber"></span></div>'
            ),
            prefer_css_page_size=True,
        )
        browser.close()
    print(f"Wrote {PDF_PATH}")


if __name__ == "__main__":
    main()
