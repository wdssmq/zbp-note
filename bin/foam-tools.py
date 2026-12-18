#!/usr/bin/env python3
"""foam-tools · 基于 foam-cli 的 zbp-note 知识库脚本工具集。

只读薄封装：笔记数据一律通过 foam-cli 的 --format json 获取，
本工具不改动笔记、llms.txt，也不执行任何 git 暂存 / 提交 / 推送。

退出码对齐 foam-cli：0 = 正常，1 = 命令错误，2 = 检查发现问题（CI 友好）。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_ISSUES = 2

ROOT = Path(__file__).resolve().parent.parent
INDEX_LINK_RE = re.compile(r"^- \[([^\]]+)\]\((notes/[^)]+)\):\s*(.*)$")
JOURNAL_HEAD_RE = re.compile(r"^## (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2})\s*$")
CANDIDATE_RE = re.compile(r"#[\w\u4e00-\u9fff]+|\[\[[^\]]+\]\]|Todo|整理|博客|zbp-note", re.I)


def foam_bin() -> str:
  """Windows 上 foam 是 .CMD shim，必须解析成绝对路径再交给 subprocess。"""
  path = os.environ.get("FOAM_CLI") or shutil.which("foam")
  if not path:
    raise RuntimeError("找不到 foam-cli：请 npm install -g foam-cli，或设置 FOAM_CLI 指向可执行文件")
  return path


def run_foam(args, root: Path, timeout: int = 60):
  cmd = [foam_bin(), *args, "--workspace", str(root)]
  try:
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)
  except (OSError, subprocess.TimeoutExpired) as exc:
    raise RuntimeError(f"foam 调用失败: {exc}") from exc


def foam_json(args, root: Path):
  proc = run_foam([*args, "--format", "json"], root)
  if proc.returncode not in (0, 2):
    raise RuntimeError(f"foam {' '.join(args)} 失败 (rc={proc.returncode}): {proc.stderr.strip()}")
  try:
    return json.loads(proc.stdout or "[]"), proc.returncode
  except json.JSONDecodeError as exc:
    raise RuntimeError(f"无法解析 foam 输出: {exc}; stdout={proc.stdout[:200]!r}") from exc


def note_paths(root: Path):
  data, _ = foam_json(["list", "notes"], root)
  return sorted({item["path"] for item in data
                 if item.get("type") == "note" and str(item.get("path", "")).startswith("notes/")})


def read_index(root: Path):
  path = root / "llms.txt"
  if not path.is_file():
    raise RuntimeError("llms.txt 不存在")
  entries, group = [], ""
  for line in path.read_text(encoding="utf-8").splitlines():
    if line.startswith("### "):
      group = line[4:].strip()
      continue
    m = INDEX_LINK_RE.match(line)
    if m:
      entries.append({"title": m.group(1), "path": m.group(2),
                      "desc": m.group(3).strip(), "group": group})
  return entries


def resolve_root(args) -> Path:
  return Path(args.workspace).resolve() if args.workspace else ROOT


def emit(data, args, lines):
  if args.json:
    print(json.dumps(data, ensure_ascii=False, indent=2))
  else:
    print("\n".join(lines))


def collect_lint(root: Path):
  issues, rc = foam_json(["lint"], root)
  return {"issues": issues, "rc": rc}


def collect_index(root: Path):
  notes = note_paths(root)
  entries = read_index(root)
  indexed = {e["path"] for e in entries}
  note_set = set(notes)
  groups = {}
  for e in entries:
    groups[e["group"]] = groups.get(e["group"], 0) + 1
  return {
    "notes": notes,
    "entries": entries,
    "missing": [p for p in notes if p not in indexed],
    "stale": [p for p in sorted(indexed) if p not in note_set],
    "no_desc": [e["path"] for e in entries if not e["desc"]],
    "groups": groups,
  }


def collect_links(root: Path):
  return {kind: foam_json(["list", kind], root)[0]
          for kind in ("placeholders", "orphans", "deadends")}


def cmd_info(args):
  root = resolve_root(args)
  proc = run_foam(["--version"], root)
  version = (proc.stdout or "").strip() or "unknown"
  notes = note_paths(root)
  tags, _ = foam_json(["list", "tags"], root)
  llms = root / "llms.txt"
  journals = sorted(p.name for p in (root / "journal").glob("*.md"))
  data = {
    "workspace": str(root), "foam_cli": version, "foam_bin": foam_bin(),
    "notes": len(notes), "tags": len(tags) if isinstance(tags, list) else None,
    "llms_txt": llms.is_file(), "llms_lines": len(llms.read_text(encoding="utf-8").splitlines()) if llms.is_file() else 0,
    "journals": journals,
  }
  emit(data, args, [
    f"workspace : {root}", f"foam-cli  : {version}", f"foam bin  : {foam_bin()}",
    f"notes/    : {len(notes)} 篇", f"tags      : {data['tags']}",
    f"llms.txt  : {'存在' if llms.is_file() else '缺失'} ({data['llms_lines']} 行)",
    f"journal/  : {len(journals)} 个文件",
  ])
  return EXIT_OK


def cmd_lint(args):
  root = resolve_root(args)
  result = collect_lint(root)
  issues = result["issues"]
  lines = [f"foam lint: {len(issues)} 个问题"]
  for it in issues:
    lines.append(f"  {it.get('path', '?')} {it.get('line', '')} "
                 f"{it.get('severity', '')} {it.get('message', it.get('rule', ''))}")
  emit({"lint": issues}, args, lines)
  return EXIT_ISSUES if issues else EXIT_OK


def cmd_index(args):
  root = resolve_root(args)
  r = collect_index(root)
  lines = [f"llms.txt 索引一致性: notes/ {len(r['notes'])} 篇, 索引 {len(r['entries'])} 条",
           f"  分组: {', '.join(f'{k} {v}' for k, v in r['groups'].items()) or '无'}"]
  lines.append(f"  未登记 (missing): {len(r['missing'])}")
  lines.extend(f"    - {p}" for p in r["missing"])
  lines.append(f"  失效链接 (stale): {len(r['stale'])}")
  lines.extend(f"    - {p}" for p in r["stale"])
  lines.append(f"  缺摘要 (no_desc): {len(r['no_desc'])}")
  lines.extend(f"    - {p}" for p in r["no_desc"])
  emit(r, args, lines)
  return EXIT_ISSUES if (r["missing"] or r["stale"]) else EXIT_OK


def cmd_links(args):
  root = resolve_root(args)
  r = collect_links(root)
  lines = ["Foam 链接健康:"]
  for kind, label in (("placeholders", "占位符"), ("orphans", "孤岛"), ("deadends", "末端")):
    lines.append(f"  {label} ({kind}): {len(r[kind])}")
    lines.extend(f"    - {it.get('path', it.get('id', '?'))}" for it in r[kind][:20])
  emit(r, args, lines)
  return EXIT_ISSUES if r["placeholders"] else EXIT_OK


def cmd_check(args):
  """一键体检：foam lint + llms.txt 索引一致性 + 链接健康。CI 用这个。"""
  root = resolve_root(args)
  lint, index, links = collect_lint(root), collect_index(root), collect_links(root)
  problems = len(lint["issues"]) + len(index["missing"]) + len(index["stale"]) + len(links["placeholders"])
  data = {"workspace": str(root), "problems": problems,
          "lint": lint["issues"], "index": index, "links": links}
  lines = [
    f"== foam-tools check · {root}",
    f"foam lint      : {len(lint['issues'])} 个问题",
    f"llms.txt 未登记 : {len(index['missing'])} / 失效: {len(index['stale'])} / 缺摘要: {len(index['no_desc'])}",
    f"占位符         : {len(links['placeholders'])} / 孤岛: {len(links['orphans'])} / 末端: {len(links['deadends'])}",
    f"结论           : {'发现 ' + str(problems) + ' 处问题 (exit 2)' if problems else '全部通过 (exit 0)'}",
  ]
  emit(data, args, lines)
  return EXIT_ISSUES if problems else EXIT_OK


def cmd_weekly(args):
  """每周归档辅助：只读汇总 journal/ 指定 ISO 周的条目与可提炼候选。"""
  root = resolve_root(args)
  try:
    target = date.fromisoformat(args.week) if args.week else date.today()
  except ValueError:
    raise RuntimeError("--week 需为 YYYY-MM-DD")
  monday = target - timedelta(days=target.weekday())
  sunday = monday + timedelta(days=6)
  items = []
  for path in sorted((root / "journal").glob("*.md")):
    cur = None
    for line in path.read_text(encoding="utf-8").splitlines():
      m = JOURNAL_HEAD_RE.match(line)
      if m:
        if cur:
          items.append(cur)
        cur = {"date": m.group(1), "time": m.group(2), "file": path.name, "lines": []}
      elif cur:
        cur["lines"].append(line)
    if cur:
      items.append(cur)
  week = [i for i in items if monday.isoformat() <= i["date"] <= sunday.isoformat()]
  for i in week:
    body = "\n".join(i["lines"]).strip()
    i["body"] = body
    i["candidate"] = bool(CANDIDATE_RE.search(body))
  candidates = [i for i in week if i["candidate"]]
  data = {"week": f"{monday} ~ {sunday}", "entries": len(week),
          "candidates": [{"file": i["file"], "date": i["date"], "time": i["time"],
                          "preview": i["body"][:80]} for i in candidates],
          "items": [{"file": i["file"], "date": i["date"], "time": i["time"],
                     "candidate": i["candidate"]} for i in week]}
  lines = [f"== 每周归档辅助 · {monday} ~ {sunday}",
           f"journal 条目: {len(week)}，可提炼候选: {len(candidates)}",
           "（本命令只读，不改动 journal/ 或 notes/）"]
  for c in candidates:
    lines.append(f"  - {c['date']} {c['time']} [{c['file']}] {c['preview']}")
  emit(data, args, lines)
  return EXIT_OK


def build_parser():
  common = argparse.ArgumentParser(add_help=False)
  common.add_argument("--workspace", help="Foam 工作区根目录（默认脚本所在仓库根）")
  common.add_argument("--json", action="store_true", help="输出 JSON")
  p = argparse.ArgumentParser(description="基于 foam-cli 的 zbp-note 知识库脚本工具集")
  sub = p.add_subparsers(dest="command", required=True)
  for name, fn, help_text in (
      ("info", cmd_info, "环境与工作区诊断"),
      ("lint", cmd_lint, "运行 foam lint（janitor 规则）"),
      ("index", cmd_index, "校验 notes/ 与 llms.txt 索引一致性"),
      ("links", cmd_links, "Foam 链接健康（占位符 / 孤岛 / 末端）"),
      ("check", cmd_check, "一键体检，CI 友好退出码"),
      ("weekly", cmd_weekly, "每周归档辅助（只读汇总 journal）"),
  ):
    sp = sub.add_parser(name, parents=[common], help=help_text)
    if name == "weekly":
      sp.add_argument("--week", help="指定日期 YYYY-MM-DD，取所在 ISO 周（默认今天）")
    sp.set_defaults(func=fn)
  return p


def main(argv=None):
  args = build_parser().parse_args(argv)
  try:
    return args.func(args)
  except (RuntimeError, OSError, KeyError) as exc:
    print(f"错误: {exc}", file=sys.stderr)
    return EXIT_ERROR


if __name__ == "__main__":
  sys.exit(main())
