import requests
import json
import os
import datetime

print("脚本开始执行...") # 添加测试打印

# --- 配置信息 ---
# 天行数据/Tikhub API Key
# 请替换为您的实际 API Key
API_KEY = "f69b02444328736481738cf23601a5aa" 
# 热榜 API 接口地址
# 例如：天行数据抖音热榜 API: "http://api.tianapi.com/douyin/index"
# 或其他热榜 API
HOT_TREND_API_URL = "https://apis.tianapi.com/networkhot/index" 
# 飞书群机器人 Webhook 地址
# 请替换为您的飞书 Webhook 地址
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/72821071-3744-47fd-8984-35ea64edcfa2"

# --- Feishu 多维表格配置 (用于数据沉淀) ---
# 请替换为您的飞书应用 ID 和 Secret
FEISHU_APP_ID = "cli_a90e632368b8dcd3"
FEISHU_APP_SECRET = "WbWckGLGAyLRUCNujyFTdP80MO6kJqHS"
# 请替换为您的多维表格 App Token 和 Table ID
# App Token 是 Base 的 ID，Table ID 是具体表格的 ID
FEISHU_TABLE_APP_TOKEN = "XA7wbwF57ag58MsDDPKcvSpmngg"
FEISHU_TABLE_ID = "tbl2K9zYBicUMhRV"

# --- 产品关联度关键词 ---
# 用于评估热榜内容与北极里产品的关联度
PRODUCT_KEYWORDS = ["化橘红", "养生", "中药", "健康", "中医", "咳嗽", "润肺", "护嗓", "排毒", "调理"]


def get_hot_trends():
    """
    从热榜 API 获取数据。
    """
    params = {
        "key": API_KEY
    }
    try:
        response = requests.get(HOT_TREND_API_URL, params=params)
        response.raise_for_status()  # 检查 HTTP 错误
        data = response.json()
        print(f"热榜 API 完整响应: {data}") # 添加日志输出
        if data.get("code") == 200:
            return data.get("result", {}).get("list", [])
        else:
            print(f"API 请求失败: {data.get('msg')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"请求热榜 API 时发生错误: {e}")
        return None

def format_hot_trends(trends_with_scores):
    """
    格式化热榜数据，生成易读的 Markdown 文本，包含关联度。
    """
    if not trends_with_scores:
        return "未能获取到热榜信息。"

    markdown_text = "## 🔥 每日热榜速递 🔥\n\n"
    for i, trend_data in enumerate(trends_with_scores):
        title = trend_data.get("title", "无标题")
        url = trend_data.get("url", "#")
        hot_value = trend_data.get("hot", "N/A")
        relevance = trend_data.get("relevance_score", 0)
        
        markdown_text += f"{i+1}. [{title}]({url}) (热度: {hot_value}, 关联度: {relevance})\n"
    
    markdown_text += "\n---\n"
    markdown_text += "💡 **北极里 AI 助手提醒**：请关注与养生/中药/家居相关内容，作为“低粉爆款”素材来源。\n"
    markdown_text += "🚀 **数据已同步至飞书多维表格**，请前往查看并标记“是否采纳”！"
    return markdown_text
    return markdown_text

def calculate_relevance_score(title, url):
    """
    根据预设关键词计算热榜内容的关联度分数。
    """
    score = 0
    content = f"{title} {url}" # 可以考虑从 API 获取更多内容
    for keyword in PRODUCT_KEYWORDS:
        if keyword in content:
            score += 1
    return score

def send_to_feishu(content):
    """
    将格式化后的内容发送到飞书群。
    """
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "msg_type": "text",
        "content": {
            "text": content
        }
    }
    try:
        response = requests.post(FEISHU_WEBHOOK_URL, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        result = response.json()
        if result.get("code") == 0:
            print("热榜信息已成功发送到飞书群。")
        else:
            print(f"发送飞书消息失败: {result.get('msg')}")
    except requests.exceptions.RequestException as e:
        print(f"发送飞书消息时发生错误: {e}")

def get_feishu_access_token():
    """
    获取飞书开放平台 Access Token。
    """
    url = "https://open.feishu.cn/open-apis/auth/v3/app_access_token/internal/"
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "app_id": FEISHU_APP_ID,
        "app_secret": FEISHU_APP_SECRET
    }
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        if not response.ok:
            print(f"写入飞书多维表格 API 错误响应: {response.json()}")
        response.raise_for_status()
        result = response.json()
        print(f"飞书 Access Token API 响应: {result}") # 添加日志输出
        if result.get("code") == 0:
            return result.get("app_access_token")
        else:
            print(f"获取飞书 Access Token 失败: {result.get('msg')}, 完整响应: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"请求飞书 Access Token 时发生错误: {e}")
        return None

def send_to_feishu_table(access_token, records):
    """
    将数据写入飞书多维表格。
    """
    if not access_token or not records:
        return

    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{FEISHU_TABLE_APP_TOKEN}/tables/{FEISHU_TABLE_ID}/records"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Feishu Bitable API 每次最多支持写入 50 条记录
    # 这里简化处理，直接发送所有记录，实际应用中可能需要分批发送
    payload = {
        "records": records
    }
    
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        if not response.ok:
            print(f"写入飞书多维表格 API 错误响应: {response.json()}")
        response.raise_for_status()
        result = response.json()
        print(f"写入飞书多维表格 API 响应: {result}") # 添加日志输出
        if result.get("code") == 0:
            print("热榜信息已成功写入飞书多维表格。")
        else:
            print(f"写入飞书多维表格失败: {result.get('msg')}, 完整响应: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"写入飞书多维表格时发生错误: {e}")

def test_feishu_table_write(app_token, table_id, feishu_access_token):
    print("开始执行飞书表格测试写入...")
    current_time = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    test_records = [{
        "fields": {
            "文本": f"最简化测试文本_{current_time}"
        }
    }]
    try:
        send_to_feishu_table(feishu_access_token, test_records)
        print("飞书表格测试写入成功！")
    except Exception as e:
        print(f"飞书表格测试写入失败: {e}")


if __name__ == "__main__":
    if (API_KEY == "YOUR_API_KEY_HERE" or
        HOT_TREND_API_URL == "YOUR_HOT_TREND_API_URL_HERE" or
        FEISHU_WEBHOOK_URL == "YOUR_FEISHU_WEBHOOK_URL_HERE" or
        FEISHU_APP_ID == "YOUR_FEISHU_APP_ID_HERE" or
        FEISHU_APP_SECRET == "YOUR_FEISHU_APP_SECRET_HERE" or
        FEISHU_TABLE_APP_TOKEN == "YOUR_FEISHU_TABLE_APP_TOKEN_HERE" or
        FEISHU_TABLE_ID == "YOUR_FEISHU_TABLE_ID_HERE"):
        print("请先在脚本中配置您的 API_KEY, HOT_TREND_API_URL, FEISHU_WEBHOOK_URL, FEISHU_APP_ID, FEISHU_APP_SECRET, FEISHU_TABLE_APP_TOKEN 和 FEISHU_TABLE_ID。")
    else:
        # Test Feishu table write
        feishu_access_token = get_feishu_access_token() # Need to get token for test
        if feishu_access_token:
            test_feishu_table_write(FEISHU_TABLE_APP_TOKEN, FEISHU_TABLE_ID, feishu_access_token)
        else:
            print("未能获取飞书 Access Token，无法执行测试写入。")

        # # Original main logic (temporarily commented out for testing)
        # trends = get_hot_trends()
        # print(f"get_hot_trends() 返回值: {trends}") # 添加日志输出
        
        # if trends:
        #     trends_with_scores = []
        #     feishu_table_records = []
            
        #     # Simple deduplication placeholder: In a real scenario, you'd check against
        #     # a persistent store (like the Feishu table itself) to avoid re-processing.
        #     # For this MVP, we'll process all and assume Feishu Bitable can handle updates/uniqueness.
            
        #     for trend in trends:
        #         title = trend.get("title", "无标题")
        #         url = trend.get("url", "#")
        #         hot_value = trend.get("hot", "N/A")
                
        #         relevance_score = calculate_relevance_score(title, url)
                
        #         trend_data = {
        #             "title": title,
        #             "url": url,
        #             "hot": hot_value,
        #             "relevance_score": relevance_score
        #         }
        #         trends_with_scores.append(trend_data)
                
        #         # Prepare record for Feishu Multi-dimensional Table
        #         feishu_table_records.append({
        #             "fields": {
        #                 "文本": title,
        #                 "标题": title,
        #                 "链接": url,
        #                 "热度": hot_value, # Feishu Bitable may require string for number fields or specific number types
        #                 "关联度": relevance_score,
        #                 "是否采纳": {"text": "未采纳"} # Initial status
        #             }
        #         })
            
        #     # 1. 发送至飞书群
        #     formatted_content = format_hot_trends(trends_with_scores)
        #     send_to_feishu(formatted_content)
            
        #     # 2. 写入飞书多维表格
        #     if feishu_table_records:
        #         access_token = get_feishu_access_token()
        #         if access_token:
        #             send_to_feishu_table(access_token, feishu_table_records)
        #         else:
        #             print("未能获取飞书 Access Token，无法写入多维表格。")
        #     else:
        #         print("没有可写入飞书多维表格的记录。")