# Sideway Notes｜考研笔记

基于 [Chirpy Starter](https://github.com/cotes2020/chirpy-starter)，使用 Jekyll 和 GitHub Pages。

## 写一篇笔记

在 `_posts` 新建 `YYYY-MM-DD-英文短标题.md`。沿用示例的文件头：
`categories` 第一项填「数一」「英一」或「专业课」，第二项可选。需要公式时填 `math: true`。
还不想公开的稿件不要提交到公开仓库。

## 部署

1. 在 GitHub 建一个仓库。优先使用 `<GitHub 用户名>.github.io`；如果已经有同名个人站，不覆盖它，应改为独立项目站。
2. 把这里的站点源码提交到仓库。在 `_config.yml` 设置 `url: "https://<用户名>.github.io"`；用户站保留空 `baseurl`，项目站设置 `baseurl: "/<仓库名>"`。
3. 在仓库的 Settings → Pages 把 Source 设为 GitHub Actions，手动运行 **Build and Deploy**（若提交后还未自动运行）。
4. 检查部署成功再打开网页。本站没设置自定义域名，不需要修改其他 DNS 记录。

[Chirpy 部署文档](https://chirpy.cotes.page/posts/getting-started/) · [写作说明](https://chirpy.cotes.page/posts/write-a-new-post/)
