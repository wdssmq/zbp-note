---
title: 文章输出 Tag
status: stable
---

# Zbp Article Tags

```html
{if Count($article.Tags)>0}
<h5 class="post-tags">
  标签：
  {foreach $article.Tags as $tag}
  <a href="{$tag.Url}" title="{$tag.Name}">{$tag.Name}</a>&nbsp;
  {/foreach}
</h5>
{/if}
```

相关：[[zbp-entry-template]] · [[html-css-js-include]]

#tag #主题 #代码片段

[zbp-entry-template]: zbp-entry-template "主入口模板示例"
[html-css-js-include]: html-css-js-include "CSS 和 JS 的引入代码"
