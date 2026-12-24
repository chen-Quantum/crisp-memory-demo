"""Exercise the public inbox puzzle offline, including a stale forwarded invite."""
import os
from pathlib import Path
import unittest

from playwright.sync_api import sync_playwright


class InboxTest(unittest.TestCase):
    def test_calendar(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            page = browser.new_page(viewport={"width": 360, "height": 800})
            page.set_default_timeout(5000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
            puzzle = page.locator("#puzzle")
            links = puzzle.get_by_role("group", name="Your calendar link")

            def choose(label):
                button = puzzle.get_by_role("button", name=label, exact=True)
                button.press("Enter")
                self.assertEqual(button.get_attribute("aria-pressed"), "true")

            # The message shown on Wednesday quotes Monday's old link.
            for day, quoted, current in [
                ("Monday", "Teams", "Teams"),
                ("Tuesday", "Zoom", "Zoom"),
                ("Wednesday", "Teams", "Zoom"),
            ]:
                with self.subTest(day=day):
                    choose(day)
                    self.assertIn(quoted, puzzle.locator(".pv-tile").first.inner_text())
                    self.assertEqual(links.locator('[aria-pressed="true"]').count(), 0)
                    self.assertEqual(puzzle.locator(".pv-title").inner_text(), "Choose a link")
                    for link in ("Teams", "Zoom"):
                        choose(link)
                        self.assertEqual(links.locator('[aria-pressed="true"]').count(), 1)
                        self.assertEqual(puzzle.locator(".pv-title").inner_text(), link)
                        feedback = ("Matches the current plan" if link == current
                                    else "Check the invitation date")
                        self.assertIn(feedback, puzzle.locator(".pv-night").inner_text())
            self.assertFalse(errors)
            browser.close()


if __name__ == "__main__":
    unittest.main()
