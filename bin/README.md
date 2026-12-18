# foam-tools

基于 [foam-cli](https://www.npmjs.com/package/foam-cli) 的一层只读薄封装，服务本库
（`zbp-note` 事实层）的日常检查与每周归档。笔记数据一律通过 `foam --format json` 获取，
工具本身**不改动笔记、`llms.txt`，也不执行任何 git 暂存 / 提交 / 推送**。

## 前提

- `foam-cli` 已安装（本机 0.48.2，pnpm 全局；CI 里用 `npm install -g foam-cli@0.48.2`）
- Python 3.10+（仅标准库）
- Windows 注意：`foam` 是 `.CMD` shim，`subprocess` 无法按名字调用，脚本内部用
  `shutil.which("foam")` 解析成绝对路径；也可用环境变量 `FOAM_CLI` 显式指定。

## 用法

```bash
bin/foam-tools <command> [--workspace DIR] [--json]

# 或
python3 bin/foam-tools.py check --json
```

`--workspace` 缺省为脚本所在仓库根；也可用 `FOAM_WORKSPACE` 环境变量。

| 命令     | 作用                                                                    | 数据来源                                  |
| -------- | ----------------------------------------------------------------------- | ----------------------------------------- |
| `info`   | 环境诊断：foam 版本、工作区、notes/tags/journal 计数、`llms.txt` 行数   | `foam --version`、`foam list`             |
| `lint`   | 运行 Foam janitor 规则（missing-heading、stale-definitions 等）         | `foam lint --format json`                 |
| `index`  | 校验 `notes/` 每篇是否登记在 `llms.txt`，并报失效链接、缺摘要、分组统计 | `foam list notes` + `llms.txt`            |
| `links`  | 链接健康：占位符 / 孤岛 / 末端                                          | `foam list placeholders/orphans/deadends` |
| `check`  | 一键体检（lint + index + links），CI 用这个                             | 上述三者汇总                              |
| `weekly` | 每周归档辅助：按 ISO 周汇总 `journal/` 条目与可提炼候选（只读）         | `journal/*.md`                            |

`weekly` 可加 `--week YYYY-MM-DD` 指定日期所在周，默认今天。
所有命令加 `--json` 输出结构化结果，便于脚本/CI 消费。

## 退出码

对齐 foam-cli 约定：`0` 正常；`1` 命令错误（foam 缺失、解析失败等）；
`2` 检查发现问题（`lint` 有问题、`index` 有未登记/失效、`links` 有占位符）。
CI 里 `foam-tools check || echo "issues found"` 即可区分「失败」与「发现问题」。

## 对应待办

- `index` / `check` 覆盖「CI / 脚本检查 `notes/` 每篇都出现在 `llms.txt` 中」。
  当前 18 篇 / 18 条人工核验通过，工具把它脚本化。
- `weekly` 覆盖「每周归档流程」的只读汇总部分；是否提炼条目进 `notes/` 仍由人工决定，
  工具不写文件、不替用户做归档。

## CI

`.github/workflows/foam-check.yml` 在 push / PR / 手动触发时跑 `check`。
该文件为本地新增，尚未经 GitHub Actions 实跑验证，推送后由 Actions 执行。

## 已知副作用

`bin/README.md` 会被 Foam 图谱索引（`foam list orphans` 会多出它），因为
`.vscode/settings.json` 的 `foam.files.exclude` 目前只有 `_site/**`、`.venv/**`、`AGENTS.md`。
若不想让工具目录进入图谱，可自行加 `bin/**`；工具未改动该配置文件。
