---
title: git status --short 与 --porcelain
status: stable
---

# Git Status Porcelain

`--short` 适合快速浏览工作区状态；`--porcelain` 提供面向脚本的稳定格式，不受颜色等用户配置影响，路径相对仓库根目录。

```bash
# 快速浏览工作区状态
git status --short
git status -s

# 脚本解析用，输出格式稳定
git status --porcelain

# 带分支信息的机器可读格式
git status --porcelain=v2

# 使用 NUL 分隔，适合处理包含空格或特殊字符的路径
git status --porcelain -z

# 判断工作区是否干净
[ -z "$(git status --porcelain)" ] && echo "clean"

# 简单场景下提取变更路径；路径有空格或涉及重命名时不要这样解析
git status --porcelain | awk '{print $2}'
```

提取路径时若需要兼容空格、特殊字符及重命名，应使用 `-z` 并按 NUL 分隔解析输出。

相关：[[git-restore-from-stash]]

#git #cli

[git-restore-from-stash]: git-restore-from-stash "从 stash 恢复文件"
