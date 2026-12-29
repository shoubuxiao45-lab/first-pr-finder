"""Browser checks for the standalone page. No GitHub credentials or network needed."""

import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright


PAGE = Path(__file__).resolve().parents[1].joinpath("index.html").as_uri()


def search_terms(page):
    destination = urlsplit(page.locator("#results").get_attribute("href"))
    assert (destination.scheme, destination.netloc, destination.path) == (
        "https", "github.com", "/search"
    )
    params = parse_qs(destination.query)
    assert params["type"] == ["issues"]
    query = params["q"][0]
    assert page.locator("#query").inner_text() == query
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    return query


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 840})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://**/*", lambda route: route.abort())
    page.clock.set_fixed_time("2024-03-06T00:01:00Z")
    page.goto(PAGE)
    assert search_terms(page) == (
        'is:issue is:open archived:false label:"good first issue" no:assignee sort:updated-desc'
    )
    page.select_option("#label", "help wanted")
    page.uncheck("#unassigned")
    page.select_option("#language", "C++")
    page.select_option("#days", "30")
    original = search_terms(page)
    page.click("#docs")
    page.click("#active")
    assert search_terms(page) == (
        'is:issue is:open archived:false language:C++ label:"documentation" '
        'updated:>=2024-02-29 sort:updated-desc'
    )
    for shortcut in ["#docs", "#active"]:
        expect(page.locator(shortcut)).to_have_attribute("aria-pressed", "true")
        page.click(shortcut)
        expect(page.locator(shortcut)).to_have_attribute("aria-pressed", "false")
    assert search_terms(page) == original
    page.select_option("#days", "7")
    expect(page.locator("#active")).to_have_attribute("aria-pressed", "true")
    page.select_option("#days", "30")
    expect(page.locator("#active")).to_have_attribute("aria-pressed", "false")
    for language in ["C#", "C++", "Python"]:
        page.select_option("#language", language)
        for days, start in [("7", "2024-02-29"), ("30", "2024-02-06"), ("90", "2023-12-08")]:
            page.select_option("#days", days)
            assert search_terms(page) == (
                f'is:issue is:open archived:false language:{language} label:"help wanted" '
                f'updated:>={start} sort:updated-desc'
            )

    # Exercise both permission outcomes without changing the system clipboard.
    page.evaluate("""Object.defineProperty(navigator, 'clipboard', {
        value: { writeText: async text => { window.savedLink = text; } }
    })""")
    page.click("#copy")
    expect(page.locator("#status")).to_contain_text("已复制")
    link = page.locator("#results").get_attribute("href")
    assert page.evaluate("window.savedLink") == link
    page.evaluate("() => { navigator.clipboard.writeText = async () => { throw Error('denied') } }")
    page.click("#copy")
    expect(page.locator("#manual")).to_be_visible()
    expect(page.locator("#manual")).to_have_value(link)
    for field in ["days", "label", "language"]:
        page.select_option("#" + field, "")
    expect(page.locator("#manual")).to_be_hidden()
    expect(page.locator("#status")).to_be_empty()
    assert search_terms(page) == "is:issue is:open archived:false sort:updated-desc"
    assert not errors, errors
    page.close()
    print(f"{width}px passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("CHROME_CHANNEL") or None)
        for screen_width in (320, 390, 768, 1280):
            check(browser, screen_width)
        browser.close()
