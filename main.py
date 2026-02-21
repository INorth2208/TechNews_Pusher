import requests
import json
import sys
import os

# 测试配置：请在此处填入您的 Server酱 Turbo 版密匙
# 让代码去云端的“保险箱”里找钥匙，而不是写在明面上
SERVERCHAN_SENDKEY = os.environ.get("SERVERCHAN_SENDKEY") 

def fetch_v2ex_hot_topics():
    """
    从 V2EX 热门主题 API 获取数据。
    """
    api_url = "https://www.v2ex.com/api/topics/hot.json"
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()  # 检查 HTTP 错误
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"请求 V2EX API 失败: {e}")
        return None

def format_topics_to_markdown(topics):
    """
    将 V2EX 热门主题格式化为 Markdown 文本。
    """
    if not topics:
        return "未能获取到 V2EX 热门主题信息。"

    markdown_text = "## 🔥 V2EX 热门主题速递 🔥\n\n"
    for i, topic in enumerate(topics[:15]): # 提取前 15 条
        title = topic.get("title", "无标题")
        url = topic.get("url", "#")
        markdown_text += f"{i+1}. [{title}]({url})\n"
    
    markdown_text += "\n---\n"
    markdown_text += "💡 **信息来源**：V2EX 热门主题"
    return markdown_text

def send_to_serverchan(title, content, sendkey):
    """
    通过 Server酱 Turbo 版接口推送消息到微信。
    """
    if not sendkey:
        print("错误：未配置 Server酱 SENDKEY，无法推送。")
        return

    serverchan_api_url = f"https://sctapi.ftqq.com/{sendkey}.send"
    payload = {
        "title": title,
        "desp": content
    }
    headers = {
        "Content-Type": "application/json"
    }
    try:
        response = requests.post(serverchan_api_url, headers=headers, data=json.dumps(payload), timeout=10)
        response.raise_for_status()
        result = response.json()
        if result.get("code") == 0:
            print("消息已成功推送到 Server酱。")
        else:
            print(f"Server酱 推送失败: {result.get('message')}, 完整响应: {json.dumps(result, ensure_ascii=False)}")
    except requests.exceptions.RequestException as e:
        print(f"请求 Server酱 API 失败: {e}")

if __name__ == "__main__":
    if not SERVERCHAN_SENDKEY and not os.environ.get("SERVERCHAN_SENDKEY"):
        print("错误：请在脚本中配置 SERVERCHAN_SENDKEY 或通过环境变量设置。")
        sys.exit(1)
    
    # 优先使用环境变量中的密匙，方便 GitHub Actions
    current_sendkey = os.environ.get("SERVERCHAN_SENDKEY", SERVERCHAN_SENDKEY)

    topics = fetch_v2ex_hot_topics()
    if topics:
        markdown_content = format_topics_to_markdown(topics)
        send_to_serverchan("V2EX 热门主题速递", markdown_content, current_sendkey)
    else:
        print("未能获取 V2EX 热门主题，跳过推送。")
