# First PR Finder

**[Open First PR Finder in English](https://shoubuxiao45-lab.github.io/first-pr-finder/?lang=en)** · [中文说明](README.md)

Find open GitHub issues by language, label and recent activity. You can also [download the standalone page](https://github.com/shoubuxiao45-lab/first-pr-finder/raw/refs/heads/main/index.html), open it locally and select **English** at the top. Filtering runs in your browser without a token or network requests.

1. Choose a programming language, issue label and update window. Select **Docs only** or **Last 7 days** a second time to restore the previous selection.
2. Optionally enter `owner/repo` or a GitHub repository URL. The page checks the format only. GitHub determines which repositories you can access.
3. Select **View on GitHub**. Check recent comments and contribution guidelines before starting. Unassigned issues may have work in progress. The linked PR filter only excludes issues with a PR linked to close them.

**Copy search link** keeps the start date fixed. **Share filters** copies an editable link to the hosted page in your current interface language, even when used offline. It recalculates the date range when opened, counting today in UTC. **Both links include the repository name if supplied.** Clear that field before sharing to omit it.

## Browser checks

Run these commands from the project directory. Only the tests need Python and Playwright.

```sh
python -m pip install "playwright>=1.45"
python -m playwright install chromium
python tests/check_search.py
```
