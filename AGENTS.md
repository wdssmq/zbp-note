## Agents

虽然 zbp-note 会在工作区里，但是并不是实际代码工程的组成部分。

本仓库是个人知识库（事实层）。
- 一文件一主题，放 notes/；随手记和吐槽放 journal/。
- 用 #标签 分类，笔记间用 [[双链]] 互指。
- 新增笔记必须同步更新 llms.txt 索引。
- llms.txt 的更新要在其他笔记已经提交或暂存（git add / git commit）后进行，确保索引与内容保持一致。
- `zblogcn/developer-application#140` 的记录由用户发起时执行：正文与评论保持原样，把可复用的知识类内容记录为 notes/ 原子笔记，标注来源并用 [[双链]] 互指；随后按上条顺序更新 llms.txt。
