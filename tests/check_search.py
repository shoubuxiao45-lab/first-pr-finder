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


def check_keyboard(browser):
    for scheme, forced in [("light", "none"), ("dark", "none"), ("dark", "active")]:
        page = browser.new_page(color_scheme=scheme, forced_colors=forced)
        page.goto(PAGE)
        if forced == "none":
            expect(page.locator("html")).to_have_css("color-scheme", scheme)
        else:
            expect(page.locator("body")).to_have_css("background-image", "none")
        for selector in ("#docs", "#active", "#language", "#label", "#days", "#repo",
                         "#unassigned", "#unlinked", "#results", "#copy", "footer a"):
            page.keyboard.press("Tab")
            control = page.locator(selector)
            expect(control).to_be_focused()
            expect(control).to_have_css("outline-style", "solid")
            expect(control).to_have_css("outline-width", "3px")
            if selector == "#docs":
                page.keyboard.press("Space")
                expect(control).to_have_attribute("aria-pressed", "true")
        page.fill("#repo", "invalid")
        expect(page.locator("#repo-error")).not_to_be_empty()
        for width in (320, 390, 768, 1280):
            page.set_viewport_size({"width": width, "height": 840})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.close()
        print(f"Keyboard and invalid state passed ({scheme}, forced colors {forced})")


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

    repo = page.locator("#repo")
    original = search_terms(page)
    repo.fill("  Octo-cat/Hello_World.js  ")
    scoped = original.replace("archived:false", "archived:false repo:Octo-cat/Hello_World.js")
    assert search_terms(page) == scoped
    repo.fill("https://github.com/Octo-cat/Hello_World.js/")
    assert search_terms(page) == scoped
    for no_owner, no_pr in [(True, True), (True, False), (False, True), (False, False)]:
        page.locator("#unassigned").set_checked(no_owner)
        page.locator("#unlinked").set_checked(no_pr)
        terms = search_terms(page).split()
        assert ("no:assignee" in terms) == no_owner
        assert ("-linked:pr" in terms) == no_pr
        assert "repo:Octo-cat/Hello_World.js" in terms
        assert page.locator("#link-hint").is_visible() == no_pr
    assert search_terms(page) == scoped
    page.click("#docs")
    assert search_terms(page) == scoped.replace("help wanted", "documentation")
    page.click("#docs")
    assert search_terms(page) == scoped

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
    for invalid in (
        "owner", "owner/", "-owner/name", "a--b/name", "owner/..", "owner/name.git",
        "owner/name is:closed", "owner/name?tab=readme", "owner/name#anchor",
        "https://github.com/owner/name/issues/1", "http://github.com/owner/name",
        "https://github.com.example.org/owner/name", "https://github.com@other.org/a/b",
        "a" * 40 + "/name", "owner/" + "b" * 101,
    ):
        repo.fill(invalid)
        expect(repo).to_have_attribute("aria-invalid", "true")
        expect(page.locator("#repo-error")).to_contain_text("owner/repo")
        expect(page.locator("#copy")).to_be_disabled()
        expect(page.locator("#results")).to_have_attribute("aria-disabled", "true")
        assert page.locator("#results").get_attribute("href") is None
        expect(page.locator("#manual")).to_be_hidden()
        expect(page.locator("#status")).to_be_empty()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    repo.fill("a" * 39 + "/" + "b" * 100)
    expect(page.locator("#repo-error")).to_be_empty()
    expect(page.locator("#copy")).to_be_enabled()
    assert "repo:" + repo.input_value() in search_terms(page)
    repo.fill("   ")
    assert search_terms(page) == original
    for field in ["days", "label", "language"]:
        page.select_option("#" + field, "")
    expect(page.locator("#manual")).to_be_hidden()
    expect(page.locator("#status")).to_be_empty()
    assert search_terms(page) == "is:issue is:open archived:false sort:updated-desc"
    repo.fill("octocat/Hello-World")
    page.reload()
    assert repo.input_value() == ""
    assert search_terms(page) == (
        'is:issue is:open archived:false label:"good first issue" no:assignee sort:updated-desc'
    )
    assert not errors, errors
    page.close()
    print(f"{width}px passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("CHROME_CHANNEL") or None)
        check_keyboard(browser)
        for screen_width in (320, 390, 768, 1280):
            check(browser, screen_width)
        browser.close()
