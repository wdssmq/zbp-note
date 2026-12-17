---
title: 后台自带 tab 结构（Emmet）
status: stable
---

# Zbp Tab Structure

后台自带的 tab 结构（Emmet 表示）：

```text
div.content-box > (ul.content-box-tabs > li > a.default-tab.current[href=#tab-basic] ^ li > a[href=#tab-notice]) + div.content-box-content > div.tab-content.default-tab#tab-basic + div.tab-content#tab-notice

```

记录自 [zblogcn/developer-application#140 Notes](https://cnb.cool/zblogcn/developer-application/-/issues/140) 评论（2026-12-10）。

相关：[[zbp-include-split]] · [[php-heredoc-strtr-template]]

#zbp #主题 #代码片段

[zbp-include-split]: zbp-include-split "应用目录与 include.php / main.php 拆分"
[php-heredoc-strtr-template]: php-heredoc-strtr-template "PHP heredoc + strtr 模板输出"
