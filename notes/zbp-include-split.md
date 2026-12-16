---
title: 应用目录与 include.php / main.php 拆分
status: stable
---

- `include.php` 只放预置函数和直接被接口调用的，其他拆出去；
- 建议拆分是，根目录下只有 `include.php` / `main.php` / `function.php` 三个，非硬性，；
    - `include.php` → `function.php` → `functions/[foo].php` / `class/[bar].php`；
    - `main.php` → `main-tab/[baz].php`，注：tab 内容用于包含进 `div.tab-content#[baz]` 内，其他部分不这么拆（不代表太长时不需要拆）；

后台 tab 结构见 [[zbp-tab-structure]]。

记录自 [zblogcn/developer-application#140 Notes](https://cnb.cool/zblogcn/developer-application/-/issues/140) 正文（2026-12-08）。

相关：[[zbp-tab-structure]] · [[php-heredoc-strtr-template]]

#zbp #应用开发
