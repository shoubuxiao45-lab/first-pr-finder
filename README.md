# First PR Finder

在 GitHub 上找一个适合自己动手的 Issue。项目提供中文搜索面板和一份认领前的检查清单。

## 使用方法

下载 [index.html](index.html)，用浏览器打开，选择项目语言和任务标签，点击「在 GitHub 查看结果」。搜索会排除已归档的仓库，按最近更新排序。

页面在本地生成搜索链接，不需要安装依赖或配置令牌。点击链接后才会访问 GitHub。

想优先找近期有讨论的任务，可以把「最近更新」设为 7、30 或 90 天。日期按 UTC 计算，包含今天。更新时间也可能来自标签变更等操作，请点进 Issue 确认维护者近期是否有回复。

## 从哪里开始

- [适合入门且无人指派的 Issue](https://github.com/issues?q=is%3Aissue%20is%3Aopen%20archived%3Afalse%20no%3Aassignee%20label%3A%22good%20first%20issue%22%20sort%3Aupdated-desc)
- [需要补充文档的 Issue](https://github.com/issues?q=is%3Aissue%20is%3Aopen%20archived%3Afalse%20no%3Aassignee%20label%3Adocumentation%20sort%3Aupdated-desc)

## 认领前检查

1. 阅读仓库的 `CONTRIBUTING.md`，确认是否欢迎这类修改、是否需要先征得维护者同意。
2. 查看最新讨论和关联的 PR。无人指派也可能已经有人在做。
3. 确认自己能复现问题或验证改动，并能用一句话描述完成条件。
4. 一次只解决一个问题，在 PR 中写清修改原因、关联的 Issue 和验证步骤。

搜索语法见 [GitHub 文档](https://docs.github.com/zh/search-github/searching-on-github/searching-issues-and-pull-requests)。
