---
title: 从 stash 恢复文件
status: stable
---

# Git Restore From Stash

```bash
# 恢复 stash 中的文件
git restore --source='stash@{0}' -- .

# 恢复 stash 中的未追踪文件
git restore --source='stash@{0}^3' -- <具体路径>
```

提炼自 [[journal/2026-09-18]]（2026-11-13 00:08:15）。

相关：[[git-status-porcelain]]

#git #cli

[journal/2026-09-18]: ../journal/2026-09-18 "2026-09-18"
[git-status-porcelain]: git-status-porcelain "git status --short 与 --porcelain"
