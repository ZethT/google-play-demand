"""Capture a full-page and a top-of-page screenshot of each dashboard tab for the report and README."""
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = HERE / "google_play_demand_dashboard.html"
OUT = HERE.parent / "figures"
TOP = {"x": 0, "y": 0, "width": 1440, "height": 925}  # the part shown in the report


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page.goto(PAGE.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(1500)
        page.screenshot(path=str(OUT / "dashboard_monetization_tab.png"), full_page=True)
        page.screenshot(path=str(OUT / "dashboard_monetization_top.png"), clip=TOP)
        page.click("#tabTrend")
        page.wait_for_timeout(1500)
        page.screenshot(path=str(OUT / "dashboard_trends_tab.png"), full_page=True)
        page.screenshot(path=str(OUT / "dashboard_trends_top.png"), clip=TOP)
        browser.close()
    print("Wrote dashboard screenshots to", OUT)


if __name__ == "__main__":
    main()
