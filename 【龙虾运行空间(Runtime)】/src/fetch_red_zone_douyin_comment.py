import os
import sys
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

RUNTIME_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OBSIDIAN_DIR = os.path.abspath(os.path.join(RUNTIME_DIR, "..", "Obsidian"))
DEEP_SEA_DIR = os.path.join(OBSIDIAN_DIR, "【深海(情报局)】")

load_dotenv(os.path.join(RUNTIME_DIR, '.env'))
BASE_URL = "https://www.ccailab.top"
USERNAME = os.environ.get("SERVICEHUB_USERNAME")
PASSTOKEN = os.environ.get("SERVICEHUB_PASSTOKEN")

def fetch_comments(video_url, video_title):
    print(f"\n=============================================")
    print(f"🎯 [北极里-深海] 红灯区特战队 - Stream 10 评论区狙击")
    print(f"=============================================")
    
    if not USERNAME or not PASSTOKEN:
        print("❌ [Error] 未能在 .env 中找到鉴权信息")
        return None
        
    endpoint = f"{BASE_URL}/api/video/douyin-comment"
    payload = {
        "username": USERNAME,
        "passtoken": PASSTOKEN,
        "video_url": video_url,
        "url_process_type": "update",
        "page_turns": 1,
        "max_results": 50,
        "order": "relevance"
    }
    
    print(f"  [Request] 正在请求目标视频评论区...")
    try:
        response = requests.post(endpoint, json=payload, timeout=90)
        if response.status_code != 200:
            print(f"❌ [Error] API 调用失败, 状态码: {response.status_code}")
            print(response.text)
            return None
            
        data = response.json()
        comments = data.get("comments", [])
        if not comments:
            print(f"⚠️ 未获取到任何评论数据")
            return None
            
        today_str = datetime.now().strftime("%Y-%m-%d")
        daily_dir = os.path.join(DEEP_SEA_DIR, today_str)
        os.makedirs(daily_dir, exist_ok=True)
        
        file_name = f"{datetime.now().strftime('%y%m%d')}_Stream_10_Douyin评论_脾胃爆款.md"
        file_path = os.path.join(daily_dir, file_name)
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"# 【Stream 10】抖音评论雷达 - 爆款评论挖掘\n\n")
            f.write(f"> **目标视频**：{video_title}\n")
            f.write(f"> **目标链接**：{video_url}\n")
            f.write(f"> **生成时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"> **本次消耗积分**：{data.get('recent_deducted_points', 0)} (剩余 {data.get('bonus_points_balance', 0)})\n")
            f.write(f"> **数据来源**：ServiceHub API直连\n\n")
            
            f.write("## 💬 高热度评论提取 (Top 50)\n\n")
            for idx, c in enumerate(comments):
                text = c.get('text', '').replace('\n', ' ')
                f.write(f"### {idx+1}. {c.get('user_nickname', '匿名')}\n")
                f.write(f"> {text}\n")
                f.write(f"- 📈 **获赞**：{c.get('like_count', 0)} | **时间**：{c.get('comment_time', '未知')}\n\n")
                
        print(f"✅ 成功! 评论数据已完美落盘至:\n  {file_path}")
        return file_path
        
    except Exception as e:
        print(f"❌ [Exception] 意料之外的错误: {str(e)}")
        return None

if __name__ == "__main__":
    test_url = "https://www.iesdouyin.com/share/video/7601480056493419954"
    test_title = "脾胃不好，吃啥都不吸收的，收好这记配方"
    saved_path = fetch_comments(test_url, test_title)
    if saved_path:
        os.system(f'open "{saved_path}"')
