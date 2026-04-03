import requests
import json
import os
import datetime

print("🚀 [Stream_20] 关键词热榜监控脚本启动...")

# --- 配置信息 ---
API_KEY = "f69b02444328736481738cf23601a5aa" 
HOT_TREND_API_URL = "https://apis.tianapi.com/douyinhot/index" 
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/72821071-3744-47fd-8984-35ea64edcfa2"

# --- Feishu 多维表格配置 ---
FEISHU_APP_ID = "cli_a90e632368b8dcd3"
FEISHU_APP_SECRET = "WbWckGLGAyLRUCNujyFTdP80MO6kJqHS"
FEISHU_TABLE_APP_TOKEN = "XA7wbwF57ag58MsDDPKcvSpmngg"
FEISHU_TABLE_ID = "tbl2K9zYBicUMhRV"

# --- 产品关联度关键词 ---
PRODUCT_KEYWORDS = ["化橘红", "养生", "中药", "健康", "中医", "咳嗽", "润肺", "护嗓", "排毒", "调理"]

def get_hot_trends():
    """从热榜 API 获取数据"""
    params = {"key": API_KEY}
    try:
        response = requests.get(HOT_TREND_API_URL, params=params)
        response.raise_for_status()
        data = response.json()
        if data.get("code") == 200:
            return data.get("result", {}).get("list", [])
        else:
            print(f"❌ API 请求失败: {data.get('msg')}")
            return None
    except Exception as e:
        print(f"❌ 请求热榜 API 时发生错误: {e}")
        return None

def calculate_relevance_score(title, url):
    """计算关联度分数"""
    score = 0
    content = f"{title} {url}".lower()
    for keyword in PRODUCT_KEYWORDS:
        if keyword in content:
            score += 1
    return score

def format_hot_trends(trends_with_scores):
    """格式化为 Markdown - 优先显示关联度高的内容"""
    if not trends_with_scores:
        return "未能获取到热榜信息。"
    
    # 按关联度降序排序，关联度相同时按热度降序
    sorted_trends = sorted(trends_with_scores, key=lambda x: (x['relevance_score'], str(x['hot'])), reverse=True)
    
    matches = [t for t in sorted_trends if t['relevance_score'] > 0]
    
    markdown_text = "## 🔴 北极里关键词雷达 (Stream_20) 🔴\n\n"
    
    if matches:
        markdown_text += f"✅ **发现 {len(matches)} 条行业高度关联热点！**\n\n"
        for i, trend_data in enumerate(matches, 1):
            title = trend_data.get("title", "无标题")
            url = trend_data.get("url", "#")
            hot_value = trend_data.get("hot", "N/A")
            markdown_text += f"🔥 **{title}**\n   - [点击查看]({url})\n   - 指数: {hot_value} | 关联权重: {trend_data['relevance_score']}\n\n"
        markdown_text += "---\n### 🌐 其他大盘热点 (Top 20)\n"
    else:
        markdown_text += "ℹ️ **今日抖音大盘未发现“养生/化橘红”直接关联爆词。**\n以下为当前大盘 Top 20 热点：\n\n"

    # 限制显示数量，避免刷屏
    display_list = sorted_trends if matches else sorted_trends[:20]
    for i, trend_data in enumerate(display_list, 1):
        if trend_data in matches: continue
        title = trend_data.get("title", "无标题")
        url = trend_data.get("url", "#")
        hot_value = trend_data.get("hot", "N/A")
        markdown_text += f"{i}. [{title}]({url}) (指数: {hot_value})\n"
        
    markdown_text += "\n---\n💡 **提示**：若雷达未触发，说明当前大盘流量主要在社会/娱乐，建议维持日常更新。"
    return markdown_text

def send_to_feishu(content):
    """发送到飞书群"""
    headers = {"Content-Type": "application/json"}
    payload = {"msg_type": "text", "content": {"text": content}}
    try:
        requests.post(FEISHU_WEBHOOK_URL, headers=headers, data=json.dumps(payload))
    except Exception as e:
        print(f"❌ 发送飞书群失败: {e}")

def get_feishu_access_token():
    """获取飞书 Token"""
    url = "https://open.feishu.cn/open-apis/auth/v3/app_access_token/internal/"
    payload = {"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET}
    try:
        response = requests.post(url, json=payload)
        return response.json().get("app_access_token")
    except:
        return None

def send_to_feishu_table(access_token, records):
    """写入飞书多维表格"""
    if not access_token or not records: return
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{FEISHU_TABLE_APP_TOKEN}/tables/{FEISHU_TABLE_ID}/records"
    headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
    try:
        requests.post(url, headers=headers, json={"records": records})
    except Exception as e:
        print(f"❌ 写入飞书表格失败: {e}")

if __name__ == "__main__":
    # 获取环境变量（云端模式支持）
    API_KEY = os.getenv("TIANAPI_KEY", API_KEY)

    trends = get_hot_trends()
    if trends:
        trends_with_scores = []
        feishu_table_records = []
        
        for trend in trends:
            # TianAPI 抖音热榜结构映射: word -> 标题, hotindex -> 热度
            title = trend.get("word") or trend.get("title") or "无标题"
            url = trend.get("url") or f"https://www.douyin.com/search/{title}"
            hot_value = trend.get("hotindex") or trend.get("hot") or "N/A"
            relevance_score = calculate_relevance_score(title, url)
            
            trends_with_scores.append({
                "title": title, "url": url, "hot": hot_value, "relevance_score": relevance_score
            })
            
            feishu_table_records.append({
                "fields": {
                    "文本": title,
                    "链接": url,
                    "热度": str(hot_value),
                    "关联度": relevance_score,
                    "是否采纳": "未采纳"
                }
            })
        
        # 结果分发 1: 飞书群 (已按 CEO 意见下线)
        # send_to_feishu(format_hot_trends(trends_with_scores))
        
        # 结果分发 2: 飞书多维表格 (已按 CEO 意见下线)
        # token = get_feishu_access_token()
        # if token:
        #     send_to_feishu_table(token, feishu_table_records)
            
        # 结果分发 3: Obsidian 落盘 (使用动态路径以适配云端运行)
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # 定位项目根目录
        current_script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_script_dir))
        
        output_dir = os.path.join(project_root, "Obsidian", "【深海(情报局)】", today)
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
            
        filename = f"{today.replace('-','')}_Stream_20_全网关键词热榜_报告.md"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# 🔴 Stream_20 全网关键词热榜 ({today})\n\n")
            f.write(format_hot_trends(trends_with_scores))
        print(f"✅ 落地闭环成功: {filepath}")
    else:
        print("ℹ️ 未发现相关热点，跳过当前任务。")