---
title: "OpenClaw的三层记忆系统设计，帮你节约token并且永久记忆化"
source: "https://mp.weixin.qq.com/s/kFFiScWKa4UNn9dE19rolA"
author:
  - "[[chal1ce]]"
published:
created: 2026-03-07
description: "前言：为什么 Agent 会\x26quot;健忘\x26quot;？用过小龙虾的朋友都有这样的体验：刚开始用的时候，Agent 聪明得像个老朋友，什么都记得。"
tags:
  - "clippings"
---
原创 chal1ce *2026年3月6日 14:29*

## 前言：为什么 Agent 会"健忘"？

用过小龙虾的朋友都有这样的体验：刚开始用的时候，Agent 聪明得像个老朋友，什么都记得。但用了一段时间后，它会忘记你之前说过的偏好、重复问同样的问题、找不到上周讨论过的项目细节或者你查看你的后台你会发现回答越来越慢，token消耗越来越大

**这不是模型的问题，这是记忆系统的问题。**

大多数人的 MEMORY.md 就是一个不断追加的文本文件，几周后就变成了几万字的流水账，净记录一些没用的东西，而每次对话的时候Agent每次都要读完整个文件，不仅仅慢又容易遗漏关键信息，因为上下文已经污染了，还会消耗多余的token。

今天我要分享的，是一套经过广大网友实战验证的 **分层记忆架构** ，原作者是推特@OnehopeA9，它借鉴了：

1、字节 OpenViking 的记忆分层思路，2、人类大脑的记忆机制（短期/长期/工作记忆）3、文件系统的索引设计

**它的核心理念是：不是换个检索工具，而是先把记忆结构做对。**

---

## 一、记忆系统的两个维度

我们的记忆系统有两套正交的分类体系：

### 维度 1：检索分层（L0/L1/L2）—— 解决"怎么找"

```
L0 (索引层)：.abstract 文件
  ↓ 100-300 tokens，快速定位主题
  
L1 (提炼层)：insights/ 和 lessons/
  ↓ 结构化知识，周/月总结
  
L2 (原始层)：每日对话日志
  ↓ 完整记录，按需查阅
```

**类比：**

- • L0 = 图书馆的目录卡片
- • L1 = 教科书和笔记本
- • L2 = 原始论文和实验记录

### 维度 2：生命周期（P0/P1/P2）—— 解决"留多久"

```
P0 (永久记忆)：身份、偏好、核心原则
  ↓ 永不过期
  
P1 (活跃项目)：当前工作的上下文
  ↓ 90 天自动归档
  
P2 (临时信息)：一次性的配置、测试数据
  ↓ 30 天自动清理
```

---

## 二、目录结构设计

小龙虾的完整的memory目录应该长这样（如果页面显示不全可以左右滑动，做三层架构，每个架构里面都有一个abstract索引，通过索引方便检索）：

```
memory/
├── .abstract                    # L0 根索引（全局导航）
├── MEMORY.md                    # 长期记忆主文件（P0/P1/P2 标签）
├── SESSION-STATE.md             # 工作缓冲区（当前会话上下文）
│
├── insights/                    # L1 提炼层
│   ├── .abstract               # insights 子目录索引
│   ├── 2026-02.md              # 月度总结
│   └── 2026-03.md
│
├── lessons/                     # L1 经验教训
│   ├── .abstract
│   └── operational-lessons.jsonl
│
├── 2026-02-18.md               # L2 原始日志（按日期）
├── 2026-02-19.md
├── 2026-03-06.md
│
└── archive/                     # 过期内容归档
    ├── 2026-01/
    └── expired-p1-p2.md
```

**关键点：**

1. 1\. 每个目录都有 `.abstract` 索引文件
2. 2\. 日志按日期命名，方便时间检索
3. 3\. 过期内容自动归档，不删除但不参与检索

---

## 三、实施步骤（手把手教程）

这一步是手动配置的，如果不想手动配置，可以直接把这个架构文章复制当成提示词塞给小龙虾，让小龙虾自己动手配置，如果怕消耗太多token，建议上coding plan。

### 第 0 步：理解检索流程（最重要）

在开始之前，先理解 Agent 应该如何使用这套系统：

```
用户提问
  ↓
1. 读 memory/.abstract (100 tokens)
  ↓ 快速定位：这个问题涉及哪些主题？

2. 判断需要哪个层级
  ↓ 需要详细上下文？→ L1
  ↓ 需要原始记录？→ L2

3. 使用 qmd 精确检索
  ↓ 在目标文件中找到相关片段

4. 按需读取完整文件
  ↓ 只在必要时打开原文

5. 回答 + 写回新信息
  ↓ 更新 L2 日志，定期提炼到 L1
```

**这个流程比"全量读 MEMORY.md"快5到10倍。**

---

### 第 1 步：创建目录结构

```
cd ~/.openclaw/workspace-你的agent名称

# 创建目录
mkdir -p memory/{insights,lessons,archive}

# 创建核心文件
touch memory/.abstract
touch memory/SESSION-STATE.md
touch memory/insights/.abstract
touch memory/lessons/.abstract
```

---

### 第 2 步：编写.abstract 索引文件

`.abstract` 是整个系统的"目录"，要精简但信息密集，前面说过这个事放索引的，所以一定内容要精简，没必要写太多东西。

**示例：memory/.abstract**

```
# Memory Index (Last updated: 2026-03-06)

## Active Topics
- AI Daily Digest 自动化 (files: 2026-03-06.md, insights/2026-03.md)
- OpenClaw 记忆系统设计 (files: 2026-03-05.md, 2026-03-06.md)
- Cron 任务调试 (files: 2026-03-06.md)

## Key Projects (P1)
- ai-daily-digest: 每日 AI 新闻聚合，8:00 自动运行
- memory-system-v2: 分层记忆架构实现

## Retrieval Hints (Keywords)
- cron, schedule, fallback, model
- memory, L0, L1, L2, P0, P1, P2
- RSS, digest, news, summary

## File Distribution
- L2 logs: 2026-02-18.md ~ 2026-03-06.md (15 files)
- L1 insights: 2026-02.md, 2026-03.md (2 files)
- L1 lessons: operational-lessons.jsonl
```

**编写原则：**

- • 控制在 100-300 tokens
- • 列出活跃主题和对应文件
- • 提供检索关键词
- • 标注文件分布情况

---

### 第 3 步：改造MEMORY.md（加生命周期标签）

把原来的流水账式MEMORY.md改成结构化的：

```
# Agent Memory

## P0 - 永久记忆 (Permanent)

### 身份
- [P0] 名称: Research Team
- [P0] 角色: 研究助手 + 自动化工程师
- [P0] 工作区: ~/.openclaw/workspace-research-team

### 用户偏好
- [P0] 回复风格: 专业、简洁、分点陈述
- [P0] 语言: 中文为主，技术术语保留英文
- [P0] 格式: Markdown，重要内容需总结

### 核心能力
- [P0] 文献综述与论文分析
- [P0] 自动化任务设计（Cron + RSS）
- [P0] 系统架构设计

---

## P1 - 活跃项目 (90天自动归档)

- [P1|expire:2026-06-01] AI Daily Digest
  - Cron ID: 979e6b60-8e1f-4672-9733-745f96e412d4
  - 时间: 每天 8:00
  - 模型: Claude (主) / MiniMax (备)

- [P1|expire:2026-05-15] Memory System V2
  - 状态: 设计中
  - 参考: OpenViking + qmd

---

## P2 - 临时信息 (30天自动清理)

- [P2|expire:2026-04-01] MiniMax API Key: sk-cp-CfBPm9...
- [P2|expire:2026-03-20] 测试 RSS 源列表
- [P2|expire:2026-03-15] Cron 调试命令备忘

---

## 检索协议

1. 先读 memory/.abstract 了解主题分布
2. 根据 P0/P1/P2 判断信息时效性
3. 使用 qmd 在目标文件中精确检索
4. 必要时读取 L1 insights 或 L2 原始日志
5. 回答后将新信息写入当日 L2 日志
```

---

### 第 4 步：建立日志写入习惯

每天的对话和重要事件，写入 `memory/YYYY-MM-DD.md` ：

**示例：memory/2026-03-06.md**

```
# 2026-03-06 Daily Log

## Morning: Cron 任务调试

**问题：** AI Daily Digest 定时任务连续失败 10 次
**原因：** 模型 \`minimax/MiniMax-M2.5\` 在 cron 隔离环境中不被允许
**解决：** 
- 主模型改为 \`anthropic/claude-sonnet-4-5\`
- 添加 fallback 逻辑到任务消息中
- 更新 API key 和 base URL 切换说明

**命令记录：**
\`\`\`bash
openclaw cron list
openclaw cron runs --id 979e6b60-8e1f-4672-9733-745f96e412d4 --limit 3
openclaw cron edit 979e6b60-8e1f-4672-9733-745f96e412d4 --model "anthropic/claude-sonnet-4-5"
```

**学到的：**

- • Cron 任务的模型权限与主会话不同
- • 需要在任务消息中明确 fallback 策略
- • API 配置要随模型切换

---

### 第 5 步：定期提炼到 L1

每周或每月，把 L2 日志中的重要内容提炼到 L1：

**示例：memory/insights/2026-03.md**

```
# 2026年3月 Insights

## Cron 任务最佳实践

从本月的调试经验中总结：

1.**模型权限隔离**
   - Cron 任务运行在 isolated session
   - 某些模型可能不被允许
   - 建议使用 Claude 等主流模型

2.**Fallback 策略**
   - 在任务消息中明确备用方案
   - 包含 API key 和 base URL 切换逻辑
   - 让 Agent 自己处理失败重试

3.**调试命令**
   \`\`\`bash
   openclaw cron runs --id <job-id> --limit 5  # 查看运行历史
   openclaw cron edit <job-id> --model <model> # 修改模型
```

---

## Memory System 设计原则

1. 1\. **分层优于扁平**
- • L0 索引 → L1 提炼 → L2 原始
	- • 每层有明确职责
3. 2\. **生命周期管理**
- • P0 永久，P1/P2 自动过期
	- • 避免记忆无限膨胀
5. 3\. **检索优先于全量读取**
- • 先读.abstract
	- • 再用 qmd 精确检索
	- • 最后按需读原文

---

### 第 6 步：接入 qmd 检索引擎

现在结构有了，该上检索加速了。

#### 6.1 安装 qmd

```
bun install -g github:tobi/qmd
```

首次运行会下载嵌入模型（约 100MB），之后可离线使用。

#### 6.2 创建 collection 并建立索引

```
cd ~/.openclaw/workspace-你的agent名称

# 添加 memory 目录到 qmd
qmd collection add memory --name agent-memory --mask "**/*.md"

# 生成嵌入向量（首次较慢）
qmd embed

# 测试检索
qmd query "cron 任务失败"
```

#### 6.3 配置为 MCP 工具

在 `.kiro/settings/mcp.json` 或 `~/.openclaw/settings/mcp.json` 中添加：

```
{
  "mcpServers":{
    "qmd":{
      "command":"/Users/你的用户名/.bun/bin/qmd",
      "args":["mcp"],
      "disabled":false,
      "autoApprove":["query","embed"]
    }
}
}
```

重启 OpenClaw 或重新连接 MCP 服务。

---

### 第 7 步：教 Agent 使用记忆系统

在 Agent 的系统提示词中加入检索协议：

```
## Memory Retrieval Protocol

When answering questions about past work, decisions, or context:

1.**Always start with L0 index**
   - Read \`memory/.abstract\` first (100-300 tokens)
   - Identify relevant topics and candidate files

2.**Use qmd for targeted search**
   - Query with specific keywords
   - Get top-k snippets with file paths

3.**Read files by priority**
   - P0 (permanent) > P1 (active) > P2 (temporary)
   - L1 (insights) for structured knowledge
   - L2 (daily logs) for detailed context

4.**Only read full files when necessary**
   - Snippets usually sufficient
   - Avoid loading entire MEMORY.md

5.**Write back new information**
   - Append to today's L2 log: \`memory/YYYY-MM-DD.md\`
   - Tag with P0/P1/P2 lifecycle
   - Update \`.abstract\` if new topic

6.**Respect lifecycle tags**
   - P0: never expires
   - P1: archive after 90 days
   - P2: delete after 30 days
```

---

### 第 8 步：自动化维护（Cron 任务）

设置 3 个定时任务来维护记忆系统：

#### 任务 1：增量更新 qmd 索引（每 2 小时）

```
openclaw cron add \
  --name "qmd-embed-update" \
  --every "2h" \
  --agent "你的agent名称" \
  --message "Run: cd memory && qmd embed --incremental"
```

#### 任务 2：清理过期记忆（每天凌晨）

创建脚本 `memory/janitor.sh` ：

```
#!/bin/bash
# Memory Janitor - 清理过期 P1/P2

TODAY=$(date +%s)
ARCHIVE_DIR="memory/archive/$(date +%Y-%m)"
mkdir -p "$ARCHIVE_DIR"

# 扫描 MEMORY.md 中的过期标签
grep -E '\[P[12]\|expire:' memory/MEMORY.md | whileread -r line; do
  EXPIRE_DATE=$(echo"$line" | grep -oP 'expire:\K[0-9-]+')
  EXPIRE_TS=$(date -d "$EXPIRE_DATE" +%s)

if [ "$TODAY" -gt "$EXPIRE_TS" ]; then
    echo"Archiving: $line"
    echo"$line" >> "$ARCHIVE_DIR/expired.md"
    # 从 MEMORY.md 中删除该行
    sed -i "/$line/d" memory/MEMORY.md
fi
done

echo "Janitor completed at $(date)"
```

添加 cron：

```
openclaw cron add \
  --name "memory-janitor" \
  --cron "0 2 * * *" \
  --agent "你的agent名称" \
  --message "Run memory janitor: bash memory/janitor.sh"
```

#### 任务 3：周度提炼（每周日晚上）

```
openclaw cron add \
  --name "weekly-insights" \
  --cron "0 20 * * 0" \
  --agent "你的agent名称" \
  --message "Weekly memory compaction:
  
1. Read all L2 logs from this week
2. Extract key insights, lessons, and decisions
3. Write to memory/insights/YYYY-MM.md
4. Update memory/.abstract with new topics
5. Report summary to user"
```

---

## 常见问题

### Q1: 只用 qmd 不做分层可以吗？

**不推荐。**

qmd 解决的是"检索速度和质量"，但如果你的 memory 文件本身是乱堆、没有层级、没有生命周期，后面还是会越来越难管。

正确顺序： **先做结构化（L0/L1/L2 + TTL），再上 qmd 做检索引擎。**

### Q2:.abstract 文件会不会也越来越大？

会，但增长速度远慢于原始日志。

建议：

- • 每月检查一次，删除不活跃的主题
- • 控制在 300 tokens 以内
- • 必要时拆分成多个.abstract（按主题）

### Q3: P1/P2 过期后能恢复吗？

可以，过期内容会移到 `memory/archive/` ，不会删除。

如果需要恢复：

```
# 查看归档
ls memory/archive/

# 恢复某条记忆
grep "关键词" memory/archive/2026-01/expired.md
# 手动复制回 MEMORY.md，更新 expire 日期
```

### Q4: 如何处理跨 Agent 的共享记忆？

两种方案：

**方案 1：共享 memory 目录**

```
ln -s ~/.openclaw/shared-memory ~/.openclaw/workspace-agent1/memory
ln -s ~/.openclaw/shared-memory ~/.openclaw/workspace-agent2/memory
```

**方案 2：使用 sessions\_send 跨 Agent 查询**

```
Agent A 需要信息时：
1. 用 sessions_send 向 Agent B 发送查询
2. Agent B 在自己的 memory 中检索
3. 返回结果给 Agent A
```

### Q5: qmd 的嵌入模型可以换吗？

可以，qmd 支持多种模型：

- • 默认：all-MiniLM-L6-v2（快速、离线）
- • 可选：OpenAI embeddings（更准确，需 API key）

修改配置：

```
qmd config set embedding-model openai
qmd config set openai-api-key sk-...
```

---

## 一些技巧

### 技巧 1：SESSION-STATE.md 作为工作缓冲区

在长对话中，Agent 的上下文窗口会被压缩。在压缩前，把重要信息"抢救"到 SESSION-STATE.md：

```
# Session State (Current Context)

## Active Task
正在设计 OpenClaw 记忆系统文章

## Key Decisions This Session
- 采用 L0/L1/L2 + P0/P1/P2 双维度架构
- 参考 OpenViking 和 qmd 方案
- 目标：公众号长文，比推文更详细

## Temporary Variables
- 文章路径: memory-system-article.md
- 参考推文: 已读取
- 当前进度: 第 5 步（qmd 接入）

## Next Steps
- [ ] 完成第 6-8 步
- [ ] 添加实测数据
- [ ] 编写常见问题
```

每次会话结束前，Agent 自动更新这个文件。下次会话开始时，先读取它来恢复上下文。

### 技巧 2：使用 JSONL 格式存储结构化经验

对于可以结构化的信息（如 bug 修复、配置模板），用 JSONL 比 Markdown 更好：

**memory/lessons/operational-lessons.jsonl**

```
{"date":"2026-03-06","category":"cron","issue":"model not allowed","solution":"use Claude in isolated sessions","command":"openclaw cron edit <id> --model anthropic/claude-sonnet-4-5"}
{"date":"2026-03-06","category":"cron","issue":"fallback strategy","solution":"include API config in task message","example":"export OPENAI_API_KEY=... && export OPENAI_API_BASE=..."}
```

检索时可以用 `jq` 或直接让 qmd 索引。

### 技巧 3：为不同类型的记忆设置不同的 qmd collection

```
# 长期知识库
qmd collection add memory/insights --name knowledge

# 操作日志
qmd collection add memory --name logs --mask "202*.md"

# 代码片段
qmd collection add snippets --name code
```

检索时指定 collection：

```
qmd query "cron 调试" --collection logs
qmd query "记忆系统设计" --collection knowledge
```

---

qmd 很强大，但它是"检索引擎"，不是"记忆系统"。就像 Google 很强大，但如果你的网站内容是一团乱麻，再好的搜索引擎也帮不了你。

希望这篇文章能帮你构建一个真正"不会健忘"的 AI Agent。  
如果你在实施过程中遇到问题，或者有更好的优化方案，欢迎在评论区讨论！

  

继续滑动看下一个

Chal1ceAI

向上滑动看下一个