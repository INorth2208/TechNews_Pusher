import requests
import sys
import json
import schedule
import time

# 配置区
API_KEY = "f69b02444328736481738cf23601a5aa"

# 天聚数行抖音热搜榜 API 地址
API_URL = "https://apis.tianapi.com/douyinhot/index"

# --- Feishu 配置 ---
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/72821071-3744-47fd-8984-35ea64edcfa2"



def fetch_douyin_hot_trends():
    if API_KEY == "你的天聚数行API_KEY":
        print("错误：请在代码顶部配置您的天聚数行API_KEY。")
        sys.exit(1)

    params = {
        "key": API_KEY
    }

    try:
        response = requests.get(API_URL, params=params)
        response.raise_for_status()  # Raises HTTPError for bad responses (4xx or 5xx)
    except requests.exceptions.RequestException as e:
        print(f"请求抖音热搜榜 API 失败: {e}")
        sys.exit(1)

    data = response.json()

    # 检查 API 返回的业务状态码
    if data.get("code") != 200:
        print(f"抖音热搜榜 API 返回错误: {data.get('msg', '未知错误')}")
        sys.exit(1)

    # 提取并返回前20条热搜
    newslist = data.get("result", {}).get("list", [])
    return newslist[:20]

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


def job():
    trends_data = fetch_douyin_hot_trends()
    if trends_data:
        print("抖音热搜榜：")
        feishu_message_content = "## 🔥 抖音热搜榜速递 🔥\n\n"
        for i, trend in enumerate(trends_data):
            title = trend.get("word", "未知标题")
            hot_value = trend.get("hotindex", "未知热度")
            print(f"[{i+1}] 热度: {hot_value} | 标题: {title}")
            feishu_message_content += f"{i+1}. 热度: {hot_value} | 标题: {title}\n"
        
        send_to_feishu(feishu_message_content)
    else:
        print("未获取到抖音热搜数据。")


if __name__ == "__main__":
    # 立即运行一次，确保启动时能获取到数据
    print("脚本启动，立即执行一次热榜抓取和通知...")
    job()

    # 设置每日定时任务
    schedule.every().day.at("09:00").do(job)
    schedule.every().day.at("15:00").do(job)
    schedule.every().day.at("21:00").do(job)

    print("已设置每日 09:00, 15:00, 21:00 自动抓取抖音热榜并通知。")
    print("脚本将持续运行，请勿关闭此窗口。")

    while True:
        schedule.run_pending()
        time.sleep(1) # 每秒检查一次调度任务
