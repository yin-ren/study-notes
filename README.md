# Go Sideway

基于 [Chirpy Starter](https://github.com/cotes2020/chirpy-starter)，使用 Jekyll 和 GitHub Pages。
线上地址：[blog.gosideway.com](https://blog.gosideway.com/)。

## 发布文章

在 `_posts` 新建 `YYYY-MM-DD-英文短标题.md`，沿用已有文章的文件头。
`categories` 第一项是大类，第二项可选；需要数学公式时填 `math: true`。
暂不公开的稿件请勿提交到公开仓库。

## 预览与部署

- 初始化本站依赖资源：`git submodule update --init assets/lib`，然后运行 `bash tools/install-math-fonts.sh`（Linux 或 Git Bash，需 Python 3）。
- 本地预览：`bundle exec jekyll serve`
- 本地校验：`tools/test.sh`
- 向 `main` 提交后，GitHub Actions 构建并更新现有自定义域名，不需要重新设置 DNS。
