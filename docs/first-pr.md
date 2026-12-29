# 第一次提 PR，先从一个失效的下载链接学起

PR（Pull Request）是你把一组改动交给项目维护者，请他们审阅并考虑合并的方式。可以先看我在自己仓库里合并的 [TLYZ-3D #2](https://github.com/shoubuxiao45-lab/TLYZ-3D/pull/2)。这个问题已经修好，读一遍就好，无需留言或重复提交。

## 1. 判断任务适不适合你

用 [First PR Finder](https://shoubuxiao45-lab.github.io/first-pr-finder/) 找到感兴趣的 Issue（问题报告）后，先读项目的 `CONTRIBUTING.md` 和最近的讨论。看看有没有人正在做，搜一下是否已有相关 PR。项目要求先认领时，按它的流程来。

动手前，试着回答三个问题。谁遇到了什么麻烦？我能重现吗？改完后怎么知道修好了？如果你能回答这三个问题，而且改动范围很小，就适合拿来练手。

## 2. 找到依据，再决定改哪里

打开案例的 [Files changed](https://github.com/shoubuxiao45-lab/TLYZ-3D/pull/2/files)，对照两份 README 里带 `-` 和 `+` 的行。项目首页和图书馆复核页原来都链接到了 `fureng.glb`，而 [v1.1.0 发布清单](https://github.com/shoubuxiao45-lab/TLYZ-3D/releases/tag/v1.1.0)里的文件叫 `furen.glb`。跟随重定向检查后，旧地址返回 404（找不到文件），新地址返回 200（请求成功）。

为什么只改这两处？工程目录 `TLYZ-3D/review/fureng/` 本来就叫 `fureng`。如果把 README 里的 `fureng` 全部替换成 `furen`，首页的图片和复核页链接也会出错。

## 3. 在网页上提交自己的修复

下面用你找到的另一个未解决的问题练习。只改文档时，可以全程用浏览器。

1. 如果你没有原仓库的写入权限，点 **Fork → Create fork**，在自己账号下创建一份副本。有写入权限时可以直接在原仓库建分支。
2. 在你能写入的仓库里，点文件列表上方的分支名，从项目指定的分支新建一个分支，例如 `docs/fix-download-link`。项目没指定时就从默认分支开始。
3. 确认页面显示新分支名，打开要改的文件，点铅笔图标编辑。用 **Preview** 检查排版，点 **Commit changes**，写明改了什么，提交到当前分支。还有文件要改时，继续用同一分支。
4. 从新分支打开改好的页面。遇到类似的下载链接，右键复制链接地址，与项目 **Releases** 对应版本下 **Assets** 里的文件链接逐一核对。按项目要求做检查，只写下自己实际验证过的结果。
5. 到原仓库点 **Pull requests → New pull request**。跨仓库时选 **compare across forks**。左边的 **base** 选原项目要合入的分支，右边的 **compare** 选你刚改的分支。检查差异，确认没有夹带无关改动，再点 **Create pull request**。

写一个能看出改了什么的标题，按项目模板写说明，最后再点一次 **Create pull request** 送出。案例里的关键信息可以用三句话讲清楚。

> 首页和图书馆复核页的模型下载链接都返回 404。两处链接已改为 v1.1.0 发布清单中的 `furen.glb`。跟随重定向检查后，新地址返回 200。

## 4. 收到评审意见后怎么办

如果维护者指出还有一个入口漏改了，先核实，再把补充修改提交到**同一个分支**。原 PR 会自动更新。回复时说清补了哪里、怎么复查的。看不懂某条意见时，引用具体那一行，说明你拿不准的地方。

## 5. 去哪里看自己的贡献

- **仓库的 Insights → Contributors** 展示默认分支上按提交统计的前 100 名贡献者，合并提交和空提交不计入。PR 合并后没看到自己，可以先检查提交作者的邮箱是否已关联 GitHub 账号。
- **个人主页的贡献图** 也记录符合条件的提 PR、开 issue 等活动。向独立仓库发起 PR 就可能有记录，无需等到合并。只留在自己 Fork 里的提交不会单独计入。

这两处统计各有规则，合并一次 PR 也不保证获得成就徽章。

GitHub 官方文档 · [从 Fork 创建 PR](https://docs.github.com/zh/pull-requests/how-tos/create-pull-requests/creating-a-pull-request-from-a-fork) · [查看项目贡献者](https://docs.github.com/zh/repositories/viewing-activity-and-data-for-your-repository/viewing-a-projects-contributors) · [个人主页贡献计算规则](https://docs.github.com/zh/account-and-profile/reference/profile-contributions-reference)
