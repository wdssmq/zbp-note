---
title: 让 AI 和你看到同一个网页
status: stable
---

# Ai Browser Share

VSCode 系的编辑器现在都内置浏览器，打开网页让 AI 读取和介入；

还有一种方法是打开一个提供远程调试端口的浏览器窗口让 AI 连接 ——

```ini
# 创建如下参数的快捷方式：
"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --user-data-dir=C:/config/dev/edge-data --remote-debugging-port=9222 --disable-sync --no-first-run --no-default-browser-check
```

然后在 AI Agent 里直接说：`连接 9222 端口`；

好像要装 `Agent Browser`；

相关：[[browser-shortcuts]]

#ai #浏览器 #vscode

[browser-shortcuts]: browser-shortcuts "浏览器快捷键"
