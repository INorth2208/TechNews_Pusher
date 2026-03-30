import os
import time
import json
import urllib.request
import ssl
from datetime import datetime

# ==============================================================================
# 北极里深海情报局 - 黄灯区聚合 API 爬虫 (天聚数行 Tianapi)
# 核心原则：只抓生肉，全量归档！
# ==============================================================================

# 动态路径适配 (Relative Paths)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
BASE_OBSIDIAN_DIR = os.path.join(PROJECT_ROOT, "Obsidian")
INTELLIGENCE_BASE = os.path.join(BASE_OBSIDIAN_DIR, "【深海(情报局)】")
API_KEY = "f69b02444328736481738cf23601a5aa"

# 黄灯区抓取源映射字典 (完整榨干 CEO 提供的所有权限)
TIANAPI_ENDPOINTS = {
    "Stream_02_抖音实时热榜(全量生肉)": "https://apis.tianapi.com/douyinhot/index",
    "Stream_05_IT与互联网洞察": "https://apis.tianapi.com/it/index", # 产品/IT维度的资讯
    "Stream_03_大健康行业快讯": "https://apis.tianapi.com/health/index", # 填补橘红竞品相关的宏观健康信息
    "Stream_01_AI快讯_天行补库": "https://apis.tianapi.com/ai/index",
    "Stream_16_财经宏观大盘": "https://apis.tianapi.com/caijing/index",
    "Stream_17_互联网综合快讯": "https://apis.tianapi.com/internet/index",
    "Stream_18_国际新闻视野": "https://apis.tianapi.com/world/index",
    "Stream_19_农业快讯_源头供应链": "https://apis.tianapi.com/nongye/index"
}

def fetch_tianapi(url):
    """天行数据通用请求底座"""
    full_url = f"{url}?key={API_KEY}&num=50" # 尝试获取最大数量，如热榜
    context = ssl._create_unverified_context()
    
    try:
        req = urllib.request.Request(full_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, context=context, timeout=15) as response:
            res_data = response.read().decode('utf-8')
            data = json.loads(res_data)
            
            if data.get('code') != 200:
                print(f"  [API Error] {data.get('msg')} (Code: {data.get('code')})")
                return []
                
            result_data = data.get('result')
            if isinstance(result_data, dict) and 'list' in result_data:
                return result_data['list']
            elif isinstance(result_data, dict) and 'newslist' in result_data:
                return result_data['newslist']
            elif isinstance(result_data, list):
                return result_data
            else:
                return [result_data]
                
    except Exception as e:
        print(f"  [Error] 请求崩溃: {e}")
        return []

def format_douyin_item(i, item):
    """抖音热搜榜单特定格式化"""
    word = item.get('word', '未知话题')
    hotindex = item.get('hotindex', 0)
    label_dict = {1:"新", 2:"热", 3:"爆", 4:"荐"}
    label = label_dict.get(item.get('label', 0), "")
    
    label_str = f" `[{label}]`" if label else ""
    return f"{i}. **{word}**{label_str} (热度: {hotindex} W)\n"

def format_news_item(i, item):
    """通用新闻资讯格式化"""
    title = item.get('title', '无标题')
    desc = item.get('description', '')
    source = item.get('source', '未知来源')
    ctime = item.get('ctime', '')
    url = item.get('url', '#')
    
    return (f"### {i}. {title}\n"
            f"- **来源**: {source} | **时间**: {ctime}\n"
            f"- **摘要**: {desc}\n"
            f"- **链接**: [原文传送门]({url})\n\n")

def main():
    today_str = datetime.now().strftime("%Y-%m-%d")
    now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n=============================================")
    print(f"🚀 [北极里-深海] 黄灯区聚合 API 管线启动 - {today_str}")
    print(f"🔑 调取密钥: {API_KEY[:6]}**** (天聚数行)")
    print(f"=============================================\n")
    
    if not os.path.exists(INTELLIGENCE_BASE):
        os.makedirs(INTELLIGENCE_BASE)

    total_items = 0
    for stream_name, url in TIANAPI_ENDPOINTS.items():
        print(f"📡 API 连线: {stream_name}")
        
        items = fetch_tianapi(url)
        time.sleep(1) # 天行免费接口限流保护
        
        if not items:
            print("❌ 抓取失败或配额超限，跳过。\n")
            continue
            
        print(f"✅ 获取高质生肉 {len(items)} 条，正在冷酷落盘...")
        total_items += len(items)
        
        date_dir = os.path.join(INTELLIGENCE_BASE, today_str)
        if not os.path.exists(date_dir):
            os.makedirs(date_dir)
            
        md_filename = f"{datetime.now().strftime('%y%m%d')}_{stream_name}_生肉库.md"
        md_filepath = os.path.join(date_dir, md_filename)
        
        with open(md_filepath, "w", encoding="utf-8") as f:
            f.write(f"# {stream_name} 极夜生肉库\n\n")
            f.write(f"> **采集时间**：{now_time}\n")
            f.write(f"> **执行人**：龙虾引擎 (黄灯区 API)\n")
            f.write(f"> **处理逻辑**：全量保留，未经任何 AI 主观过滤截断。供人类/二次引擎后续切片使用。\n\n")
            f.write("---\n\n")
            
            for i, item in enumerate(items, 1):
                if 'word' in item: # 抖音热榜结构
                    f.write(format_douyin_item(i, item))
                else: # 通用新闻结构
                    f.write(format_news_item(i, item))
                    
            f.write("\n---\n*黄灯区全量生肉归档完毕。*\n")
                
        print(f"💾 落盘闭环: {md_filename} 已生成。\n")

    print(f"🎉 [统计] 黄灯区全量扫描达标，共入库原生态切片 {total_items} 条。")

if __name__ == "__main__":
    main()
