---
title: PHP heredoc + strtr 模板输出
status: stable
---

# Php Heredoc Strtr Template

使用 PHP 模块语法代替拼接输出 ——

```php
$tpl = <<<HTML
<p>${foo}</p> ← 直接嵌入变量，heredoc 解析时由 PHP 插值替换
<p>{{bar}}</p> ← 纯字符占位，后续处理时替换为实际内容
HTML;

// 对于占位符，可以定义一个键值映射，然后一次性替换进去
$map = [
    '{{bar}}' => '实际内容',
];
// $tpl 定义后不要再改值
$rlt= strtr($tpl, $map);

```

以及，仍然只在要处理的 html 很简单时使用。。复杂的用模板机制……

见：`https://docs.zblogcn.com/php/dev-examples/template/zbp-build-template.md`

记录自 [zblogcn/developer-application#140 Notes](https://cnb.cool/zblogcn/developer-application/-/issues/140) 评论（2026-12-08）。

相关：[[zbp-include-split]] · [[zbp-tab-structure]]

#php #代码片段 #模板

[zbp-include-split]: zbp-include-split "应用目录与 include.php / main.php 拆分"
[zbp-tab-structure]: zbp-tab-structure "后台自带 tab 结构（Emmet）"
