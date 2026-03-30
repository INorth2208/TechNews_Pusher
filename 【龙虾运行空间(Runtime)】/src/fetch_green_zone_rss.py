import os
import time
import json
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime
import re

# ==============================================================================
# 北极里深海情报局 - 绿灯区自动化爬虫 v3 (阿冲【选题物料】格式精编版)
# ==============================================================================

# 动态路径适配 (Relative Paths)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
BASE_OBSIDIAN_DIR = os.path.join(PROJECT_ROOT, "Obsidian")
INTELLIGENCE_BASE = os.path.join(BASE_OBSIDIAN_DIR, "【深海(情报局)】")
ZHIPU_API_KEY = "d972d5bffeb64db5adcf42e4e24f5f7d.LY0epHt9Nhr7AdGa"

# 绿灯区抓取源
FEEDS = {
    "Stream_01_AI最前沿新闻": "https://hnrss.org/newest?q=AI",
    "Stream_08_极客工具预警": "https://hnrss.org/show", # Show HN的独立开发者产品
    "Stream_08b_GitHub星榜单": "https://mshibanami.github.io/GitHubTrendingRSS/daily/all.xml", # 全球每日飙升开源库
    "Stream_12_商业宏观洞察": "https://36kr.com/feed",
    "Stream_13_SaaS搞钱实录": "https://hnrss.org/newest?q=revenue"
}

def call_llm_format(items_text, stream_name, source_url):
    """调用 Zhipu LLM 将生肉强制格式化为『极夜物料库格式』"""
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ZHIPU_API_KEY}"
    }
    
    prompt = (
        f"你是北极里工厂的冷酷情报官。我要你把今天抓取到的 {stream_name} 资讯进行格式化清洗，变成公众号的【选题原始物料】。\n\n"
        f"数据源为：{source_url}\n\n"
        f"请从以下生肉情报中，**挑选出最有价值的 3-5 条**（不要列出全部，只选最硬核、最能写出爆款公号文的）。\n"
        f"然后，严格按照以下 Markdown 格式输出（不要输出任何开场白或解释语，直接输出物料块）：\n\n"
        "## 物料00X — [你自己提炼的极具网感的标题，必须包含原链接：[标题](Link)]\n\n"
        "- **来源**：[根据来源填写如 Hacker News / 36氪]\n"
        "- **发布时间**：[提炼出的具体日期]\n"
        "- **原文摘要**：[用 2 句话极其精简地总结这件事是啥]\n"
        "- **为什么重要**：[以商业化/极客视角的冷酷洞察，点评它的价值，比如它是颠覆了什么，还是个新的套利机会]\n"
        "- **适合角度**：[选填：普通人机会视角 / 产品视角 / 争议视角 / 工具拆解视角]\n"
        "\n---\n\n"
        f"【以下是今日的生肉数据】：\n{items_text}"
    )
             
    data = {
        "model": "glm-4-flash",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2
    }
    
    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers)
        with urllib.request.urlopen(req, timeout=40) as response:
            res_json = json.loads(response.read().decode('utf-8'))
            return res_json['choices'][0]['message']['content']
    except Exception as e:
        print(f"⚠️ LLM 提炼超时或失败: {e}")
        return "> ⚠️ API 调度异常。物料提炼失败，请手动查阅生肉库。"

def fetch_rss(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=15) as response:
            xml_data = response.read()
            items = []
            try:
                root = ET.fromstring(xml_data)
                for item in root.findall('./channel/item')[:10]:
                    title = item.find('title')
                    link = item.find('link')
                    desc = item.find('description')
                    date = item.find('pubDate')
                    
                    t_text = title.text.strip() if title is not None and title.text else "无标题"
                    l_text = link.text.strip() if link is not None and link.text else ""
                    d_text = desc.text.strip() if desc is not None and desc.text else "无正文"
                    date_text = date.text.strip() if date is not None and date.text else "未知时间"
                    items.append({'title': t_text, 'link': l_text, 'desc': d_text, 'date': date_text})
            except Exception:
                # 触发正则降级解析 (应对野生非标 RSS)
                print("    [Warning] XML 畸形，切换到正则暴力解析...")
                xml_str = xml_data.decode('utf-8', errors='ignore')
                raw_items = re.findall(r'<item(?:.*?)?>(.*?)</item>', xml_str, re.DOTALL | re.IGNORECASE)
                for i_block in raw_items[:10]:
                    t = re.search(r'<title>(.*?)</title>', i_block, re.DOTALL | re.IGNORECASE)
                    l = re.search(r'<link>(.*?)</link>', i_block, re.DOTALL | re.IGNORECASE)
                    d = re.search(r'<description>(.*?)</description>', i_block, re.DOTALL | re.IGNORECASE)
                    pd = re.search(r'<pubDate>(.*?)</pubDate>', i_block, re.DOTALL | re.IGNORECASE)
                    
                    t_text = t.group(1).replace('<![CDATA[','').replace(']]>','').strip() if t else "无标题"
                    l_text = l.group(1).strip() if l else ""
                    d_text = d.group(1).replace('<![CDATA[','').replace(']]>','').strip() if d else "无正文"
                    date_text = pd.group(1).strip() if pd else "未知时间"
                    items.append({'title': t_text, 'link': l_text, 'desc': d_text, 'date': date_text})
            
            for item in items:
                d_text = re.sub(r'<[^>]+>', '', item['desc'])
                if len(d_text) > 400: d_text = d_text[:400] + "..."
                item['desc'] = d_text
                
            return items
    except Exception as e:
        print(f"  [Error] 抓取链断裂: {e}")
        return []

def main():
    today_num_str = datetime.now().strftime("%Y%m%d")[2:] # 格式如 260325
    today_full = datetime.now().strftime("%Y-%m-%d")
    now_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    print(f"\n=============================================")
    print(f"🚀 [北极里-深海] V3 绿灯区抓取 (严格执行极夜选题格式 - {today_full})")
    print(f"=============================================\n")
    
    if not os.path.exists(INTELLIGENCE_BASE):
        os.makedirs(INTELLIGENCE_BASE)

    total_items = 0
    for stream_name, url in FEEDS.items():
        print(f"📡 猎取目标: {stream_name} \n  └─ 地址: {url}")
        
        time.sleep(3) 
        
        items = fetch_rss(url)
        
        if not items:
            print("❌ 抓取失败或防爬拦截。跳过当前线。\n")
            continue
            
        print(f"✅ 获取生肉 {len(items)} 条，呼叫 LLM 执行极夜格式精编...")
        total_items += len(items)
        
        # 组装文本
        raw_text = ""
        for i, item in enumerate(items, 1):
            raw_text += f"[链接]: {item['link']}\n[标题]: {item['title']}\n[时间]: {item['date']}\n[正文]: {item['desc']}\n\n"
            
        formatted_material = call_llm_format(raw_text, stream_name, url)
        
        # 新架构: 日期文件夹 -> 不同领域信息
        date_dir = os.path.join(INTELLIGENCE_BASE, today_full)
        if not os.path.exists(date_dir):
            os.makedirs(date_dir)
            
        md_filename = f"{today_num_str}_{stream_name}_原始物料库.md"
        md_filepath = os.path.join(date_dir, md_filename)
        
        # 覆写或新写 Markdown 文件
        with open(md_filepath, "w", encoding="utf-8") as f:
            f.write(f"# {today_num_str}_{stream_name}原始物料库\n\n")
            f.write(f"**采集时间**：{now_time}（北京时间）\n")
            f.write(f"**执行人**：极夜（深海情报抓取）\n")
            f.write(f"**覆盖渠道**：{url}\n\n")
            f.write("---\n\n")
            f.write(formatted_material + "\n\n")
            f.write("*原始物料自动化归档完毕。供极夜筛选入选题池使用。*\n")
                
        print(f"💾 落盘闭环: {stream_name} 报告已生成 -> {md_filename}\n")

    print(f"🎉 [统计] 所有管线扫描完毕，共获取高质生肉 {total_items} 条并已格式化。")

if __name__ == "__main__":
    main()
