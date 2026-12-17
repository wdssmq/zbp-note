---
title: cSpell - VSCode 插件
status: stable
---

# Vscode Cspell

### 插件地址

Code Spell Checker - Visual Studio Marketplace

[https://marketplace.visualstudio.com/items?itemName=streetsidesoftware.code-spell-checker](https://marketplace.visualstudio.com/items?itemName=streetsidesoftware.code-spell-checker "Code Spell Checker - Visual Studio Marketplace")

### 有啥用

帮你在 VSCode 中检查英文拼写错误，虽然是弱提醒。

### 使用姿势

一些拼接变量或者特殊命名需要保留然后让插件不要报错，可以对其进行配置；

```json
{
	"settings": {
		"cSpell.words": [
			"blogpath"
		]
	}
}
```

相关：[[vscode-intelephense]] · [[vscode-window-policy]]

#vscode #cSpell

[vscode-intelephense]: vscode-intelephense "intelephense - VSCode 插件"
[vscode-window-policy]: vscode-window-policy "新窗口打开的策略"
