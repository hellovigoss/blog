# CodeCrafter Blog

静态技术博客，部署在 GitHub Pages。

## 结构

- `posts/`：Markdown 原稿（每篇一个 `.md`，`posts/legacy/` 为 2015 旧文归档）
- `docs/`：构建产物，GitHub Pages 从该目录发布
- `assets/css/style.css`：站点样式

## 新增文章

1. 在 `posts/` 新建 Markdown 文件，首行为 `# 标题`
2. 运行 `python3 build.py`，产物输出到 `docs/`
3. 提交并推送，GitHub Pages 自动更新
