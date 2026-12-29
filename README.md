# First PR Finder

**[打开在线版](https://shoubuxiao45-lab.github.io/first-pr-finder/)** · [下载单文件版](https://github.com/shoubuxiao45-lab/first-pr-finder/raw/refs/heads/main/index.html) · [第一次提 PR](docs/first-pr.md) · [English](README.en.md)

用中文筛选适合第一次贡献的 GitHub Issue。选好项目语言后，试试[最近一周更新的文档任务](https://shoubuxiao45-lab.github.io/first-pr-finder/#label=documentation&days=7&unassigned=1&unlinked=1)，可以直接排除已指派或已关联 PR 的 Issue。

<a href="https://shoubuxiao45-lab.github.io/first-pr-finder/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/preview-dark.png">
    <img src="docs/preview.png" width="760" alt="First PR Finder 搜索面板，已选择文档和最近七天">
  </picture>
</a>

## 使用方法

1. 打开在线版，或下载 `index.html` 后在浏览器中打开。页面默认中文，右上角可以切换到[英文版](https://shoubuxiao45-lab.github.io/first-pr-finder/?lang=en)。切换时保留当前筛选条件。
2. 选好语言和任务标签。想在某个项目里找任务，可在「指定仓库」输入 `octocat/Hello-World` 或粘贴 `https://github.com/octocat/Hello-World`。留空即可搜索所有仓库。
3. 点击「在 GitHub 查看结果」。想直接打开相同的 GitHub 查询，可用「复制搜索链接」，其中的起始日期固定不变。
4. 点击已选中的快捷按钮，即可还原原来的标签或时间范围。切换快捷筛选不会改变仓库、语言和指派状态。

想把筛选条件存为书签或发给朋友，可点击「分享筛选」。即使使用单文件版，复制的也是当前界面语言的在线版链接。打开后可以继续调整，最近 7、30 或 90 天按打开当天的 UTC 日期重新计算。点击「恢复默认」即可清空自定义筛选。

**两种链接都会包含已填写的仓库名。** 若不方便公开，请先清空「指定仓库」。粘贴 Issue 详情页等无效地址时，查看结果和复制链接会暂时停用，修正或清空后即可继续。页面只检查格式，仓库是否存在、是否有权访问需在 GitHub 确认。

「只改文档」会把当前任务标签换成 `documentation`。请阅读 Issue 的具体要求，确认工作量适合自己。

面板会跟随系统切换浅色和深色。用 Tab 键移动焦点，按空格键可切换快捷筛选和复选框。

面板在浏览器内生成链接，不需要配置令牌，筛选时不发送网络请求。打开结果时，GitHub 会按最近更新时间排序并排除已归档的仓库。

想优先找近期有讨论的任务，可以把「最近更新」设为 7、30 或 90 天。日期按 UTC 计算，包含今天。更新时间也可能来自标签变更等操作，请点进 Issue 确认维护者近期是否有回复。

## 怎么减少重复认领

「尚未指派」只检查有没有负责人。有时别人已经提交了 PR，Issue 依然无人指派。想避开这些任务，可以同时勾选「排除已关联 PR 的任务」。

这个选项使用 GitHub 的 [`-linked:pr` 搜索条件](https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests#search-for-linked-issues-and-pull-requests)，只能排除建立了关闭关联的 PR。有人在评论里说正在处理，或只是提到某个 PR，仍可能出现在结果里。

## 从哪里开始

- [适合入门且无人指派的 Issue](https://github.com/search?type=issues&q=is%3Aissue%20is%3Aopen%20archived%3Afalse%20no%3Aassignee%20label%3A%22good%20first%20issue%22%20sort%3Aupdated-desc)
- [需要补充文档的 Issue](https://github.com/search?type=issues&q=is%3Aissue%20is%3Aopen%20archived%3Afalse%20no%3Aassignee%20label%3Adocumentation%20sort%3Aupdated-desc)

## 认领前检查

1. 阅读仓库的 `CONTRIBUTING.md`，确认是否欢迎这类修改、是否需要先征得维护者同意。
2. 查看最新讨论和关联的 PR。无人指派也可能已经有人在做。
3. 确认自己能复现问题或验证改动，并能用一句话描述完成条件。
4. 一次只解决一个问题，在 PR 中写清修改原因、关联的 Issue 和验证步骤。

搜索语法见 [GitHub 文档](https://docs.github.com/zh/search-github/searching-on-github/searching-issues-and-pull-requests)。

## 找到任务之后

[跟着一个真实的下载链接修复学提 PR](docs/first-pr.md)。从核对发布文件名开始，看看怎样在网页上建分支、检查改动和回复评审。最后附有查看贡献记录的方法。

如果你在用 First PR Finder 时遇到问题，欢迎[按贡献指南反馈或提交改进](CONTRIBUTING.md)。请用公开示例替代私有仓库名。

## 本地验证

只有运行测试需要 Python 和 Playwright。下面的检查覆盖中英文切换、六种屏幕宽度、浅色与深色模式、模拟强制颜色模式、键盘焦点、仓库地址校验与恢复、快捷筛选的组合与还原、跨年与闰日、特殊字符编码、分享链接的重开与校验，以及浏览器不允许写入剪贴板时的手动复制。

```sh
python -m pip install "playwright>=1.45"
python -m playwright install chromium
python tests/check_search.py
```
