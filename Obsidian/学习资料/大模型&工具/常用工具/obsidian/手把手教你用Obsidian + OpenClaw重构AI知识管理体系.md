---
title: "手把手教你用Obsidian + OpenClaw重构AI知识管理体系"
source: "https://mp.weixin.qq.com/s/xN3enA4Nc1f83pQr6_wZyQ"
author:
  - "[[WaytoAGI小谷]]"
published:
created: 2026-03-07
description: "卡尔教你搭建一套能自己进化、实现图文日更的 AI 知识管理体系。"
tags:
  - "clippings"
---
原创 WaytoAGI小谷 *2026年3月5日 20:22*

3月3日晚8点共学，我们邀请到了 知名AI博主卡尔 。

对！就是 「卡尔的AI沃茨」 的卡尔。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/OviaV5sL7k5JIHHdr6BfCVNLppzib30Jrqm4dPicgYj6eZU0rUyPSsmUFStM89aRvria0KkyqTwhrdp5fY3WKmGkzibiaoe0Zw1iad6ia6aTy3fynj4/640?wx_fmt=png&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=0)

他是前字节大模型算法工程师，从大厂出来之后全力做 AI 自媒体，现在是公众号 AI 自媒体 Top10 玩家。

这次他带着三周前刚刚完成“彻底重构”的经验，手把手教大家怎么 用 Obsidian 和 OpenClaw 搭建 一套能自己进化、甚至能帮他实现图文日更的 AI 知识管理体系 。

本文是这场直播的部分内容整理，欢迎观看完整回放。

📺 直播回放：通往AGI之路视频号

![Image](https://mmbiz.qpic.cn/sz_mmbiz_png/OviaV5sL7k5KnKO9HlqeGdq0Jm4tYzicVQ4OMFCic4w448hbwxTuP6Bfo3ckeYQ9iatW8WBnWkpYmW59rSTGCGCD8s5T7BSW0G4RUOTq2IvEgpc/640?wx_fmt=png&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=1)

### 为什么选择 Obsidian

卡尔不是一开始就选 Obsidian 的，他用过 Notion、滴答、飞书，几乎把主流笔记工具都走了一遍，但一直没有彻底转。

之所以迟迟没转，是因为他在 GPT 积累了一个非常懂他的记忆体系，换平台就没了。

让他下定决心的，是想清楚了一件事，与其靠某个平台的私有记忆，不如自己建一套可控的知识库，再用 AI 工具赋予它 活的能力 。

Obsidian 和其他工具最本质的区别是： 它的底层就是一堆普通的 Markdown 文件，存在你本地电脑里。

![Image](https://mmbiz.qpic.cn/sz_mmbiz_png/OviaV5sL7k5ITfZsxPwQkE3FGFyvPRL9VFqibAdGtsWRf0pa39XWhRPnGbGQj4zgPNHBBpKkoo90sAlhJC8VmaA7PE19uEfkPibLysZhGjJrNA/640?wx_fmt=png&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=2)

这对 AI 工作流来说意义很大。AI Agent 读写它不需要任何专属 API，不需要账号授权，就是直接操作文件夹，跟操作普通文档一样。

Notion 和飞书是线上产品，数据在别人的服务器上，AI 每次要读写都要走 API，慢、贵、有限制。Obsidian 就没有这些问题。

卡尔还提到一个信号，越来越多的新创业项目开始以"Obsidian 形态"为原型来设计产品，原因就是 本地文件 + Markdown + 双向链接 ，和 AI Agent 的工作方式天然契合。

### 第一步：把信息统一收进来

知识管理体系的第一个痛点，不是整理，是入口太分散。

卡尔每天要处理的信息量很大，光每日更新的消息就有五六千条，散落在飞书、苹果备忘录、各类网站、订阅源里。他的方案是装三个关键插件：

![图片](https://mmbiz.qpic.cn/mmbiz_png/OviaV5sL7k5LzIt4nbTvhyjKDNjeULAoQexuGsfF25CYEQX0E0ic2s7gLUXzTqb1iaJIT2ibPOnibX0QerUsAGqXD8XjMSxJF5yArh3tQuUgOFl0/640?wx_fmt=png&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=3)

1. 1.飞书文档下载插件

可以把飞书文档（普通文档、视频、PDF）批量下载成 Markdown，直接导入 Obsidian。唯一的例外是飞书多维表格，结构特殊，他选择保留在飞书里。

迁移并不意味着要放弃所有现有工具，让 Obsidian 主导“知识沉淀”这件事就够了。

1. 2.Obsidian Web Clipper（剪藏工具）

用来抓网页内容。相比直接复制粘贴，它会自动保留来源链接，自动打 tag，tag 规则可以自定义。

这些元数据是后续 AI 整理时最有用的线索。抓图片或视频时偶尔会丢视频本体，但链接还在，追溯很方便。

1. 3.微信笔记同步助手

微信里的图片、链接直接同步到 Obsidian。

这是他在微信生态里找到的唯一一家能同时同步 Notion、思源笔记、Obsidian 的工具，不是广告，真的是自来水。在微信搜索"笔记同步助手"，找那个紫色 logo 的公众号就能找到。

![Image](https://mmbiz.qpic.cn/sz_mmbiz_png/OviaV5sL7k5LSo8XqaiazBDGYo5NXSOPj8IQ5oRtugoic1zoLTWpibBRhgoY6REng90HM3k0fsLZpIAVjh02cCaw9glL4oPfNs7KiaibesoicMWxD0/640?wx_fmt=png&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=4)

这三个插件 解决了桌面端内容入库的问题 。剩下比较难处理的是各平台的视频和社交媒体内容。

卡尔推荐两个工具， X Reader 和 Agent Reach ，能覆盖小红书、公众号、B 站、YouTube、抖音、GitHub 等平台，连评论区都能抓，用 cookie 登录，比反向代理不容易被封。

关于视频内容的收录，卡尔的建议是，没看过的视频先存链接，不要直接让 AI 全文处理，因为你不确定里面到底有没有你想要的知识。如果已经确定要看，再用 Obsidian AI 视频笔记插件生成摘要，然后收录。

### 第二步：搭建AI 能读懂的文件结构

信息进来了，下一个问题是怎么放。

很多人在 Obsidian 文件结构上花大量时间，卡尔的看法是，网上有快5000种不同的文件结构方案，大家混淆了一件事： "完美的文件夹"是给人浏览用的，给 AI 用的文件夹，只要路径说清楚、AI 能读懂，就够了。

他推荐的起点是 GitHub 上的一个中文版初始文件结构项目：

![Image](https://mmbiz.qpic.cn/mmbiz_png/OviaV5sL7k5KmwHg6oGQKiaX4RZyFsh1ooD6iaibh7CouAR6ZBsMDxWRBibO8WkJ5xN9xIHuGJLAACvmlAkdhE128vkYk1QNUQkJIRHgyZrfSkTs/640?wx_fmt=png&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=5)

结构大概是： 收件箱、日记、项目研究、知识库、资源管理系统 。卡尔在这个基础上加了一个"工作流存储"目录，用来放提示语模板、公众号发布 SOP、视频号发布 SOP 等。

如果你在网上看到某个更好的文件结构，他的建议是，不需要重构一遍，把链接发给 AI，让它看看有哪些当前目录里没有的东西，追加进去就行。

![图片](https://mmbiz.qpic.cn/mmbiz_png/OviaV5sL7k5L138MeaLb0o06K3OibZzWgKfqxib1HbYO9cEGE0vdlhg4bnQ8HbXPF0zibQZibBiciaEHaSiaiaE5dIiaBJqgTdKW3bEgwkXIz8p3x0ALk/640?wx_fmt=png&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=6)

### 第三步：用 Code X 把整理自动化

有了结构， 下一步是让 AI 帮你持续维护它，而不是靠自己手动整理。

卡尔 把 Code X 作为管理 Obsidian 的主力工具 ，而不是直接在 Obsidian 侧边栏用 AI 对话。

Claude Code 本身的局限在于，一次性只能创建三个新建对话，无法管理定时任务，每次启动要读取一条很长的信息链条，上下文成本较高。

Code X 更适合用来管理文件结构。 它默认绑定一个目录，可以直接连接到 Obsidian 的文件夹。

![Image](https://mmbiz.qpic.cn/sz_mmbiz_jpg/OviaV5sL7k5JOhic6Ba5UeE3yTa5qGYNcH6ia15iaTOMbQXJ8XLlBibb7Aem9SXPEpCWB8RbY3p38e4n135XSzB1YVYlrNlhu3hIZngEWoibmXl1E/640?wx_fmt=jpeg&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=7)

卡尔每天用它做的事情包括：整理下载文件夹、对稿子做批量优化、把单个 Markdown 文件拆分重组、设置自动化任务定时执行。

他的整体分工逻辑是： 轻量任务先丢给 Code X，解决不了再交给 Claude Code，再解决不了才用 OpenClaw。 用一段时间之后自然就知道什么任务适合哪个工具。

### 进阶：OpenClaw 让知识库活起来

如果说 Code X 是在本地管文件， OpenClaw 做的就是更主动的事情。

卡尔在本地的 Mac Mini 上跑了一个 OpenClaw，平时主要用于复杂的定时任务和联网信息获取。

它有 心跳机制和 Cron 支持 ，可以让 Agent 按计划自动扫描知识库、整理新增内容、发送日报，不需要你去手动触发。卡尔目前在测试，让 Claude Code 每天晚上12点强制唤醒一次 OpenClaw，如果唤醒失败就发通知给他。

在接入方式上，他 推荐通过飞书或 Discord 连接 OpenClaw 。飞书里可以配置多个 OpenClaw 应用，共享同一套 Gateway 和记忆体系，但可以配置不同的工具。Discord 的好处是有不同频道，可以在后台同时跑多个任务。

![Image](https://mmbiz.qpic.cn/mmbiz_jpg/OviaV5sL7k5KYibaEUHo46C9ykzsnnZoBiaWs9MM5ial0FnicibRn56sIVibUMq5nZpDiczwLCfJFoJwcunMFXzD5P0nhxiclqRTGYVBkLey0p6vYMwg/640?wx_fmt=jpeg&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=8)

他还分享了一个思路， 在 OpenClaw 的 agents 配置文件（Markdown 格式）里写清楚哪些内容要整理到哪个目录 ，这样 OpenClaw 接收到新信息之后就可以直接帮你写到对应的文件夹，不需要二次整理。

### 防止 AI 发疯：软链接 + Git 备份

很多人对 AI 管理本地文件有一个顾虑，万一 AI 发疯乱删怎么办？卡尔给出了两个具体的防护措施。

软链接 ，在操作系统层面建立软链接，让 OpenClaw 只能访问 Obsidian 的特定文件夹。这样不会把权限全开，也不怕 Agent 乱动其他文件。

Git 版本备份 ，Code X 会在执行命令前后做版本存储，可以随时回退。卡尔说，他在 Git 上做了一个私有的全内容备份，你删掉，我就把它下载下来重新装。对于担心 AI 误删 Obsidian 内容的，这确实是很好的兜底方案。

![Image](https://mmbiz.qpic.cn/sz_mmbiz_jpg/OviaV5sL7k5Jia2ibRegdx2N3yR3nicNAo2Y8LK7v5YbT2feO6tibTdq4PwU6jAY2tTwOJSKCoMoKexn88d5hDEvaOZibDQTxVwyzyAlYSicVPYSsQ/640?wx_fmt=jpeg&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=9)

他自己的做法更极端，直接把本地除了 Download 文件夹以外的 所有内容都同步到了 iCloud ，扩到了 2T 套餐。

但真的不建议大家用这种邪修方法。正常人的方案就是： 给 OpenClaw 做软链接，只开 Obsidian 目录的权限，配上 Git 备份。

### 遗忘检测：卡尔真棒

直播里有一个挺好玩的细节。

卡尔发现和 Claude 对话到五六十轮之后，它的遗忘速度明显加快，之前记住的偏好和 skill 会悄悄消失。

他的检测方法是设置一个确认指令，如果 Claude 还能回复 "卡尔真棒" 这几个字，说明它还记得，如果不行，就意味着要开新对话了。

![Image](https://mmbiz.qpic.cn/mmbiz_jpg/OviaV5sL7k5JJibhbb9nFt0gne0gia6Mp1IQRkZkmA3zFfyWe72SPKwOSQZD2MIymGlNAOPrQIyYqjibibGXgH3Ly3Vom5C4POvibYqBZ5ktnesBg/640?wx_fmt=jpeg&from=appmsg&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=10)

一个 非常实用的上下文健康检测机制 ，对于重度用户来说值得参考！

### 写在最后

Obsidian 的安装门槛比你想的低，真正难的是 想清楚你要管理什么，以及让 AI 读懂你的文件夹。

如果你现在想开始，可以去 GitHub 上搜中文版 Obsidian 初始文件结构，下载下来作为起点，不需要从零搭。

如果你已经在用 Obsidian，可以把你和 AI 的对话里提到的"文件管理习惯"，整理成 agents 的 Markdown 配置文件，让 Code X 或 Claude Code 读懂你的目录逻辑，就可以开始自动化整理了。

卡尔还写了完整的图文版配置教程，包括所有插件的链接，直播里提到的细节在文章里都有：

[Obsidian+OpenClaw组合技！花9分钟重构你的AI知识管理体系](https://mp.weixin.qq.com/s?__biz=Mzg3MTk3NzYzNw==&mid=2247505302&idx=1&sn=d0cc0321dfc5963f2bb55b980d51e077&scene=21#wechat_redirect)

你现在用的是哪套笔记工具？看完后考虑迁移到 Obsidian 吗？

欢迎留言聊聊。

  

  

👀 近期看点

  

[全网5000万播放up主《Dear 李华》幕后：从选题到变现，一次性说清](https://mp.weixin.qq.com/s?__biz=MzkzMzQ5MDA5Ng==&mid=2247503722&idx=1&sn=2d8b4c1d843b357b5d417d524492f69f&scene=21#wechat_redirect)

[两部AI漫剧登上腾讯热榜第一，他们踩了哪些坑？](https://mp.weixin.qq.com/s?__biz=MzkzMzQ5MDA5Ng==&mid=2247503702&idx=1&sn=2d97aa0c3b438cb3d6ff9e6f420e770a&scene=21#wechat_redirect)

[你的龙虾还在搬砖，海辛&阿文的龙虾已经住进了豪宅](https://mp.weixin.qq.com/s?__biz=MzkzMzQ5MDA5Ng==&mid=2247503635&idx=1&sn=75765d555e0bc5f748c3acb17835584e&scene=21#wechat_redirect)

[属于Agent的文件协议来了！Selfware让Agent之间无缝传递上下文](https://mp.weixin.qq.com/s?__biz=MzkzMzQ5MDA5Ng==&mid=2247503577&idx=1&sn=0e0b7a552c22baefa31eb0e363d13156&scene=21#wechat_redirect)

继续滑动看下一个

通往AGI之路

向上滑动看下一个