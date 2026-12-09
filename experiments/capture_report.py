"""Verify the offline report filter and capture the SunTech exhibit."""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence" / "suntech-cati-radari"


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(
            viewport={"width": 1220, "height": 590}, device_scale_factor=1.5
        )
        page.context.set_offline(True)
        browser_errors = []
        page.on("pageerror", lambda error: browser_errors.append(str(error)))
        page.goto((EVIDENCE / "once" / "scan.html").as_uri())
        assert page.locator("#measurements tbody tr:visible").count() == 31
        page.locator("#filter").fill("izole edilemeyen örnek")
        assert page.locator("#no-results").is_visible()

        page.goto((EVIDENCE / "fark" / "comparison.html").as_uri())
        page.locator("#filter").fill("uygunluk_skoru_hesapla")
        rows = page.locator("#measurements tbody tr:visible")
        assert rows.count() == 1
        assert rows.first.locator("td").all_inner_texts()[2:] == [
            "Eşleşti",
            "6",
            "5",
            "-1",
            "47",
            "44",
            "-3",
        ]
        assert not browser_errors, browser_errors
        page.screenshot(path=EVIDENCE / "comparison-filtered.png")
        browser.close()
    print("Offline scan and comparison reports verified.")


if __name__ == "__main__":
    main()
