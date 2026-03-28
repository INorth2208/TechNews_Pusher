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

def save_douyin_data(url):
    print(f"\n=============================================")
    print(f"🚀 [北极里-深海] 红灯区特种作战 - Stream 03 抖音主页 API直连")
    print(f"=============================================")
    
    if not USERNAME or not PASSTOKEN:
        print("❌ [Error] 未能在 .env 中找到 SERVICEHUB_USERNAME 或 SERVICEHUB_PASSTOKEN")
        return None
        
    endpoint = f"{BASE_URL}/api/video/douyin-data?platform=douyin"
    payload = {
        "username": USERNAME,
        "passtoken": PASSTOKEN,
        "url_type": "homepage",
        "url_process_type": "update",
        "raw_url_inputs": url,
        "page_turns": 1,
        "platform": "douyin"
    }
    
    print(f"  [Request] 正在连接 ServiceHub 高速专线...")
    try:
        response = requests.post(endpoint, json=payload, timeout=60)
        if response.status_code != 200:
            print(f"❌ [Error] API 调用失败, 状态码: {response.status_code}")
            print(response.text)
            return None
            
        data = response.json()
        videos = data.get("videos", [])
        if not videos:
            print(f"⚠️ 未获取到任何视频数据")
            return None
            
        # 以第一个视频的博主信息为准
        nickname = videos[0].get("nickname", "未知博主")
        sec_uid = videos[0].get("sec_uid", "")
        
        # 准备写入 Markdown
        today_str = datetime.now().strftime("%Y-%m-%d")
        daily_dir = os.path.join(DEEP_SEA_DIR, today_str)
        os.makedirs(daily_dir, exist_ok=True)
        
        file_name = f"{datetime.now().strftime('%y%m%d')}_Stream_03_Douyin主页_{nickname}.md"
        file_path = os.path.join(daily_dir, file_name)
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"# 【Stream 03】抖音竞品雷达 - {nickname}\n\n")
            f.write(f"> **生成时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"> **目标链接**：{url}\n")
            f.write(f"> **博主标识**：{sec_uid}\n")
            f.write(f"> **本次消耗积分**：{data.get('recent_deducted_points', 0)} (剩余 {data.get('bonus_points_balance', 0)})\n")
            f.write(f"> **数据来源**：ServiceHub API直连\n\n")
            
            f.write("## 📌 核心作品库 (前20条数据)\n\n")
            for idx, v in enumerate(videos[:20]):
                desc = v.get('desc', '无标题').replace('\n', ' ')
                f.write(f"### {idx+1}. {desc}\n")
                f.write(f"- **发布时间**：{v.get('conv_create_time', '未知')}\n")
                f.write(f"- 📈 **互动数据**：**点赞** {v.get('digg_count', 0)} | **收藏** {v.get('collect_count', 0)} | **评论** {v.get('comment_count', 0)} | **分享** {v.get('share_count', 0)}\n")
                f.write(f"- **视频长度**：{v.get('duration', 0) // 1000} 秒\n")
                f.write(f"- 🔗 **播放地址**：[点击前往]({v.get('share_url', '')})\n")
                if v.get('cover'):
                    f.write(f"- 🖼️ **封面图**：\n  ![]({v.get('cover')})\n")
                f.write("\n---\n\n")
                
        print(f"✅ 成功! 数据已完美落盘至:\n  {file_path}")
        return file_path
        
    except Exception as e:
        print(f"❌ [Exception] 意料之外的错误: {str(e)}")
        return None

if __name__ == "__main__":
    test_url = "https://v.douyin.com/MMg-PxUo4x8/"
    saved_path = save_douyin_data(test_url)
    if saved_path:
        os.system(f'open "{saved_path}"')
