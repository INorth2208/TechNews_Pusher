import requests
import json
import sys
import os
from openai import OpenAI
import datetime

# --- 环境变量配置（保险箱模式）---
TIANAPI_KEY = os.environ.get("TIANAPI_KEY")
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
SERVERCHAN_SENDKEY = os.environ.get("SERVERCHAN_SENDKEY")
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK")

def check_env_vars():
    if not TIANAPI_KEY:
        print("错误：环境变量 TIANAPI_KEY 未设置。请设置天聚数行的 API Key。")
        sys.exit(1)
    if not DEEPSEEK_API_KEY:
        print("错误：环境变量 DEEPSEEK_API_KEY 未设置。请设置 DeepSeek 的 API Key。")
        sys.exit(1)
    if not SERVERCHAN_SENDKEY:
        print("错误：环境变量 SERVERCHAN_SENDKEY 未设置。请设置 Server酱 的 Key。")
        sys.exit(1)
    if not FEISHU_WEBHOOK:
        print("错误：环境变量 FEISHU_WEBHOOK 未设置。请设置飞书群机器人的 Webhook 地址。")
        sys.exit(1)

# --- 业务动作一：抓取生肉 ---
def fetch_douyin_hot_trends():
    """
    从天行数据“抖音热搜榜”API 获取前20条热点标题。
    """
    api_url = "https://apis.tianapi.com/douyinhot/index"
    params = {"key": TIANAPI_KEY}
    try:
        response = requests.get(api_url, params=params, timeout=10)
        response.raise_for_status()  # 检查 HTTP 错误
        data = response.json()
        if data.get("code") != 200:
            print(f"天行数据抖音热搜榜 API 返回错误: {data.get('msg', '未知错误')}")
            return None
        newslist = data.get("result", {}).get("list", [])
        titles = [item.get("word", "") for item in newslist[:20]]
        return titles
    except requests.exceptions.RequestException as e:
        print(f"请求天行数据抖音热搜榜 API 失败: {e}")
        return None

# --- 业务动作二：大模型提炼（核心）---
def analyze_with_deepseek(hot_trends):
    """
    调用 DeepSeek API 对热点进行提炼。
    """
    if not hot_trends:
        return "未能获取到抖音热搜数据，无法进行大模型分析。"

    client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")
    system_prompt = (
        "你目前担任北极里MCN机构的王牌医疗健康内容总监。公司旗下核心品牌为【健寿堂】，专注于中医养生调理、解决亚健康痛点，并通过提供‘一对一定制化私密中医咨询’获取精准的高客单价询盘。\n"
        "\n"
        "你的任务是：我将给你今天抖音的前 20 条热搜。请你以极度敏锐的商业嗅觉，从中挑选出 1-3 条最容易与【现代人亚健康痛点（如：熬夜脱发、脾胃虚寒、女性气血不足、湿气重、失眠焦虑等）】自然结合的条目。宁缺毋滥。\n"
        "\n"
        "⚠️ 合规红线： 严禁使用“包治包好”、“处方”等违禁医疗词汇。切入点必须是“现象科普”转“私域咨询”。\n"
        "\n"
        "请严格按照以下格式输出你的策划案（直接输出，不要废话）：\n"
        "\n"
        "🔥 爆款热点： [填入热搜标题]\n"
        "🎯 痛点人群： [精准描绘这个热点能打中的哪类亚健康人群，例如：长期熬夜导致肝胆火旺的职场人]\n"
        "💡 前3秒黄金钩子： [写一句极其抓人眼球、能让人立刻停下划屏幕的短视频开头文案。带有极强的网感和悬念]\n"
        "🎬 转化逻辑与脚本框架： > - 引入： [如何用热点事件自然切入痛点]\n"
        "\n"
        "放大： [如何描述该痛点不解决的严重后果，制造痛点共鸣]\n"
        "\n"
        "留资（核心）： [如何自然地引导用户私信或留言咨询，例如：“每个人的体质不同，这几个调理误区你中了几个？发你的舌苔图，健寿堂老中医帮你一对一辨证……”]\n"
        "\n"
        "---"
    )
    user_message = "今天抖音热搜榜前20条如下：\n" + "\n".join([f"- {t}" for t in hot_trends])

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=500,
            top_p=1,
            frequency_penalty=0,
            presence_penalty=0
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"调用 DeepSeek API 失败: {e}")
        return "大模型分析失败，请检查 API 配置或网络连接。"

# --- 业务动作三：推送到微信 ---
def push_to_wechat(title, content):
    """
    通过 Server酱 Turbo 版接口推送消息到微信。
    """
    if not SERVERCHAN_SENDKEY:
        print("错误：未配置 Server酱 SENDKEY，无法推送。")
        return

    serverchan_api_url = f"https://sctapi.ftqq.com/{SERVERCHAN_SENDKEY}.send"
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

def push_to_feishu(title, content):
    """
    通过飞书群机器人 Webhook 推送消息。
    """
    if not FEISHU_WEBHOOK:
        print("错误：未配置 FEISHU_WEBHOOK，无法推送。")
        return

    # 飞书机器人支持 Markdown 格式
    feishu_content = f"## {title}\n\n{content}"
    payload = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True,
                "enable_forward": True
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "content": feishu_content,
                        "tag": "lark_md"
                    }
                }
            ]
        }
    }
    headers = {
        "Content-Type": "application/json"
    }
    try:
        response = requests.post(FEISHU_WEBHOOK, headers=headers, data=json.dumps(payload), timeout=10)
        response.raise_for_status()
        result = response.json()
        if result.get("code") == 0:
            print("消息已成功推送到飞书群。")
        else:
            print(f"飞书群机器人推送失败: {result.get('msg')}, 完整响应: {json.dumps(result, ensure_ascii=False)}")
    except requests.exceptions.RequestException as e:
        print(f"请求飞书群机器人 API 失败: {e}")

if __name__ == "__main__":
    check_env_vars()

    print("开始抓取抖音热搜榜...")
    hot_trends = fetch_douyin_hot_trends()

    if hot_trends:
        print("抖音热搜榜抓取成功，开始大模型分析...")
        analysis_result = analyze_with_deepseek(hot_trends)
        
        today_date = datetime.date.today().strftime("%Y年%m月%d日")
        title = f"北极里情报：{today_date} 抖音热点分析"
        
        print("大模型分析完成，开始推送消息...")
        
        # 物理隔离容错：Server酱 推送
        try:
            push_to_wechat(title, analysis_result)
        except Exception as e:
            print(f"Server酱 推送过程中发生未预期错误: {e}")

        # 物理隔离容错：飞书推送
        try:
            push_to_feishu(title, analysis_result)
        except Exception as e:
            print(f"飞书推送过程中发生未预期错误: {e}")

    else:
        print("未能成功抓取抖音热搜榜，跳过后续分析和推送。")
