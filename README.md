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

## 文章管理后台

站内入口：[blog.gosideway.com/admin/](https://blog.gosideway.com/admin/)。
使用 [Pages CMS](https://app.pagescms.org/) 登录 GitHub，安装时仅选此仓库。
正文和配图分别存放在 `_posts` 和 `assets/img/uploads`。
主分支保存即排队发布，未保存时草稿在当前浏览器；请勿把私密草稿提交到这个公开仓库。
含 LaTeX、Kramdown 标记或折叠答案时优先使用编辑器的 Source 模式。
