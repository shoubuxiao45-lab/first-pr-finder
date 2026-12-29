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


def check_sharing(page):
    default = search_terms(page)
    page.evaluate("""Object.defineProperty(navigator, 'clipboard', {
        value: { writeText: async text => { window.savedLink = text; } }
    })""")
    page.select_option("#label", "")
    page.select_option("#days", "30")
    page.uncheck("#unassigned")
    page.check("#unlinked")
    page.fill("#repo", " https://github.com/Octo-cat/Example.js/ ")
    expect(page.locator("#share-hint")).to_contain_text("包含仓库名")
    for language, encoded in (("C#", "C%23"), ("C++", "C%2B%2B")):
        page.select_option("#language", language)
        page.click("#share")
        expect(page.locator("#status")).to_contain_text("已复制筛选链接")
        shared = page.evaluate("window.savedLink")
        fragment = urlsplit(shared).fragment
        assert shared == "https://shoubuxiao45-lab.github.io/first-pr-finder/#" + fragment
        assert encoded in fragment
        assert parse_qs(fragment, keep_blank_values=True) == {
            "language": [language], "days": ["30"], "label": [""], "repo": ["Octo-cat/Example.js"],
            "unassigned": ["0"], "unlinked": ["1"],
        }
        assert not urlsplit(page.url).fragment

    page.evaluate("() => { navigator.clipboard.writeText = async () => { throw Error('denied') } }")
    page.click("#share")
    manual = page.locator("#manual")
    expect(manual).to_have_value(shared)
    expect(manual).to_be_focused()
    expect(manual).to_have_attribute("aria-label", "可手动复制的筛选链接")
    page.click("#copy")
    expect(manual).to_have_value(page.locator("#results").get_attribute("href"))
    expect(manual).to_have_attribute("aria-label", "可手动复制的搜索链接")
    # A pending clipboard request must not overwrite feedback for newer filters.
    page.evaluate("() => { navigator.clipboard.writeText = () => new Promise(ok => window.finishCopy = ok) }")
    page.click("#share")
    page.select_option("#language", "Java")
    page.evaluate("() => window.finishCopy()")
    expect(page.locator("#status")).to_be_empty()
    page.click("#reset-filters")
    expect(manual).to_be_hidden()
    assert search_terms(page) == default

    # Only navigate locally. Reopen a day later to test the UTC date boundary.
    page.clock.set_fixed_time("2024-03-07T00:01:00Z")
    page.goto(PAGE + "#" + fragment)
    page.reload()
    scoped = ('is:issue is:open archived:false repo:Octo-cat/Example.js language:C++ '
              '-linked:pr updated:>=2024-02-07 sort:updated-desc')
    assert search_terms(page) == scoped
    page.select_option("#label", "documentation")
    page.select_option("#days", "7")
    page.click("#docs")
    page.click("#active")
    assert search_terms(page) == scoped
    for shortcut in ("#docs", "#active", "#docs", "#active"):
        page.click(shortcut)
    assert search_terms(page) == scoped
    page.click("#reset-filters")
    expect(page.locator("#query")).to_have_text(default)
    assert not urlsplit(page.url).fragment
    page.go_back()
    expect(page.locator("#query")).to_have_text(scoped)

    page.goto(PAGE + "#language=C%23&label=documentation&days=7")
    expect(page.locator("#query")).to_have_text(
        'is:issue is:open archived:false language:C# label:"documentation" '
        'no:assignee updated:>=2024-03-01 sort:updated-desc'
    )
    page.click("#docs")
    page.click("#active")
    assert search_terms(page) == default.replace('label:', 'language:C# label:')
    page.evaluate("Object.defineProperty(navigator, 'clipboard', { value: undefined })")
    page.click("#share")
    expect(manual).to_be_visible()
    assert "repo=" not in manual.input_value()

    for invalid in ("days=8", "days", "days=7&days=30", "days=7&%64ays=7", "label=unknown",
                    "language=C++", "unassigned=true", "unlinked=2", "unknown=1",
                    "days=" + "7" * 520, "repo=owner/name%20is:closed", "repo=owner/name&repo=other/name", "repo=%ZZ"):
        page.evaluate("""hash => new Promise(resolve => {
            window.addEventListener("hashchange", () => resolve(), {once: true});
            location.hash = hash;
        })""", "days=30&" + invalid if invalid.startswith("label=") else "label=bug&" + invalid)
        expect(page.locator("#status")).to_contain_text("无效")
        assert search_terms(page) == default
        expect(manual).to_be_hidden()


def check_keyboard(browser, english=False):
    for scheme, forced in [("light", "none"), ("dark", "none"), ("dark", "active")]:
        page = browser.new_page(color_scheme=scheme, forced_colors=forced)
        page.goto(PAGE)
        if forced == "none":
            expect(page.locator("html")).to_have_css("color-scheme", scheme)
        else:
            expect(page.locator("body")).to_have_css("background-image", "none")
        for selector in ("#locale", "#docs", "#active", "#language", "#label", "#days", "#repo",
                         "#unassigned", "#unlinked", "#reset-filters", "#results", "#copy",
                         "#share", "footer a"):
            page.keyboard.press("Tab")
            control = page.locator(selector)
            expect(control).to_be_focused()
            expect(control).to_have_css("outline-style", "solid")
            expect(control).to_have_css("outline-width", "3px")
            if selector == "#locale" and english:
                page.keyboard.press("Enter")
                expect(control).to_be_focused()
                expect(page.locator("html")).to_have_attribute("lang", "en")
            if selector == "#docs":
                page.keyboard.press("Space")
                expect(control).to_have_attribute("aria-pressed", "true")
        widths = (320, 390, 561, 621, 768, 1280) if english else (320, 390, 768, 1280)
        page.check("#unlinked")
        page.fill("#repo", "a" * 39 + "/" + "b" * 100)
        for width in widths:
            page.set_viewport_size({"width": width, "height": 840})
            search_terms(page)
        page.fill("#repo", "invalid")
        expect(page.locator("#repo-error")).not_to_be_empty()
        for width in widths:
            page.set_viewport_size({"width": width, "height": 840})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        lang = page.locator("html").get_attribute("lang")
        page.close()
        print(f"Keyboard and layout passed ({lang}, {scheme}, forced colors {forced})")


def check_locale(browser):
    page = browser.new_page(locale="en-US", viewport={"width": 320, "height": 840})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(PAGE + "#language=C%23&label=bug&days=30&repo=octo%2Ftest&unlinked=1")
    switch = page.locator("#locale")
    expect(switch).to_have_text("English")
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
    original = search_terms(page)
    original_url = page.url
    page.click("#docs")
    page.click("#active")
    filtered = search_terms(page)
    switch.click()
    expect(switch).to_have_text("中文")
    expect(switch).to_have_attribute("lang", "zh-CN")
    expect(page.get_by_role("group", name="Quick filters")).to_be_visible()
    expect(page.get_by_role("combobox", name="Language")).to_have_value("C#")
    expect(page.locator("#share-hint")).to_contain_text("include the repository name")
    assert search_terms(page) == filtered
    assert page.url == original_url
    page.click("#docs")
    page.click("#active")
    assert search_terms(page) == original

    page.evaluate("""Object.defineProperty(navigator, 'clipboard', {
        value: { writeText: async text => { window.savedLink = text; } }
    })""")
    page.click("#share")
    expect(page.locator("#status")).to_contain_text("Filter link copied")
    shared = page.evaluate("window.savedLink")
    assert urlsplit(shared).query == "lang=en"
    switch.click()
    expect(page.locator("#status")).to_contain_text("已复制筛选链接")
    page.click("#share")
    assert page.evaluate("window.savedLink") == shared.replace("?lang=en", "")
    page.evaluate("() => { navigator.clipboard.writeText = () => new Promise(ok => window.finishCopy = ok) }")
    page.click("#copy")
    switch.click()
    page.evaluate("() => window.finishCopy()")
    expect(page.locator("#status")).to_contain_text("GitHub search link copied")
    page.evaluate("() => { navigator.clipboard.writeText = async () => { throw Error('denied') } }")
    manual = page.locator("#manual")
    for button, kind in [("#share", "Filter"), ("#copy", "Search")]:
        page.click(button)
        expect(manual).to_be_focused()
        expect(manual).to_have_attribute("aria-label", kind + " link to copy manually")
        value = manual.input_value()
        switch.click()
        expect(page.locator("#status")).to_contain_text("手动复制")
        switch.click()
        expect(manual).to_have_value(value)
        expect(manual).to_have_attribute("aria-label", kind + " link to copy manually")
        expect(page.locator("#status")).to_contain_text("manually")

    page.fill("#repo", "bad")
    switch.click()
    expect(page.locator("#repo-error")).to_contain_text("请输入")
    switch.click()
    expect(page.locator("#repo-error")).to_contain_text("Enter owner/repo")
    expect(page.locator("#share")).to_be_disabled()
    expect(page.locator("#copy")).to_be_disabled()
    assert page.evaluate(r"""!/[\u4e00-\u9fff]/.test([
        document.title, document.querySelector('meta[name=description]').content,
        document.querySelector('form').innerText, document.querySelector('footer').innerText,
        ...[...document.querySelectorAll('option, h1, header p')].map(n => n.textContent),
        ...[...document.querySelectorAll('[aria-label], [placeholder]')].map(n => n.ariaLabel || n.placeholder)
    ].join(''))""")
    page.evaluate("location.hash = 'days=8'")
    expect(page.locator("#status")).to_contain_text("Invalid filter link")
    switch.click()
    expect(page.locator("#status")).to_contain_text("无效")
    switch.click()
    page.click("#reset-filters")
    expect(page.locator("#status")).to_be_empty()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    page.reload()
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
    page.goto(PAGE + "?lang=en#" + urlsplit(shared).fragment)
    expect(page.locator("html")).to_have_attribute("lang", "en")
    assert search_terms(page) == original
    page.goto(PAGE + "?lang=en#days=8")
    expect(page.locator("#status")).to_contain_text("Invalid filter link")
    page.goto(PAGE + "?lang=unknown")
    expect(page.locator("html")).to_have_attribute("lang", "zh-CN")
    assert not errors, errors
    page.close()
    print("Language switching passed")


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
        expect(page.locator("#share")).to_be_disabled()
        expect(page.locator("#results")).to_have_attribute("aria-disabled", "true")
        assert page.locator("#results").get_attribute("href") is None
        expect(page.locator("#manual")).to_be_hidden()
        expect(page.locator("#status")).to_be_empty()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    repo.fill("a" * 39 + "/" + "b" * 100)
    expect(page.locator("#repo-error")).to_be_empty()
    expect(page.locator("#copy")).to_be_enabled()
    expect(page.locator("#share")).to_be_enabled()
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
    check_sharing(page)
    assert not errors, errors
    page.close()
    print(f"{width}px passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("CHROME_CHANNEL") or None)
        check_keyboard(browser)
        check_keyboard(browser, english=True)
        check_locale(browser)
        for screen_width in (320, 390, 768, 1280):
            check(browser, screen_width)
        browser.close()
