"""Exercise the published search and a saved result at the project subpath."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SLUG = ROOT.name


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as api:
        shutil.copytree(ROOT / "dist", Path(tmp) / SLUG)
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=tmp)
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = api.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        try:
            for width in (1280, 390, 320):
                page = browser.new_page(viewport={"width": width, "height": 844})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                base = f"http://127.0.0.1:{server.server_port}/{SLUG}/"
                roster = "https://coolcode.ca/voterecord/data/members.json"
                votes = "https://coolcode.ca/voterecord/#mp=105811"
                page.route(roster, lambda route: route.fulfill(
                    headers={"Access-Control-Allow-Origin": "*"},
                    json={"profiles": [[105811, "Tako Van Popta", "Langley Township—Fraser Heights"]]},
                ))
                page.goto(base)
                page.screenshot(path=str(screenshots / f"{width}.png"))
                expect(page.locator("#selected")).to_contain_text("Halifax West")
                page.fill("#query", "Yukon")
                expect(page.locator("#member option")).not_to_have_count(0)
                page.select_option("#member", label="Brendan Hanley · Yukon")
                page.get_by_role("button", name="Show history").click()
                expect(page.locator("#selected")).to_contain_text("Brendan Hanley")
                page.select_option("#from", value=page.locator("#to").input_value())
                expect(page.locator("#delta")).to_contain_text("equal")
                page.reload()
                expect(page.locator("#selected")).to_contain_text("Brendan Hanley")
                page.fill("#query", "xxneverfound")
                expect(page.locator("#status")).to_contain_text("No matching")
                page.goto(base + "?name=Tako+Van+Popta&riding=Langley+Township%E2%80%94Fraser+Heights&from=2026-q4&to=2027-q1")
                expect(page.locator("#votes a")).to_have_attribute("href", votes)
                expect(page.locator("#votes a")).to_be_in_viewport()
                expect(page.locator("#dates")).to_contain_text("2026-01-01 to 2026-03-31")
                expect(page.locator("#dates")).to_contain_text("2026-04-01 to 2026-06-30")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.screenshot(path=str(screenshots / f"langley-{width}.png"), full_page=True)
                page.fill("#query", "Yukon")
                page.select_option("#member", label="Brendan Hanley · Yukon")
                page.get_by_role("button", name="Show history").click()
                expect(page.locator("#votes")).to_contain_text("couldn’t identify")
                expect(page.locator("#votes a")).to_have_attribute("href", "https://coolcode.ca/voterecord/")
                page.goto(base + "?name=Unknown&riding=Elsewhere")
                expect(page.locator("#selection")).to_be_hidden()
                expect(page.locator("#status")).to_contain_text("No unique")
                page.goto(base + "results/tako-van-popta-langley-township-fraser-heights/")
                expect(page.locator("#votes a")).to_have_attribute("href", votes)
                page.unroute(roster)
                page.route(roster, lambda route: route.abort())
                page.goto(base)
                expect(page.locator("#votes")).to_contain_text("could not load")
                expect(page.locator("#selected")).to_contain_text("Halifax West")
                page.goto(base + "results/lena-metlege-diab-halifax-west/")
                expect(page.locator("main")).to_contain_text(
                    "Quarterly spending history"
                )
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                assert not errors, errors
                page.close()
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
