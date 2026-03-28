import os
import sys
import json
import requests
import hashlib
from datetime import datetime
from dotenv import load_dotenv

RUNTIME_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OBSIDIAN_DIR = os.path.abspath(os.path.join(RUNTIME_DIR, "..", "Obsidian"))
DEEP_SEA_DIR = os.path.join(OBSIDIAN_DIR, "【深海(情报局)】")

load_dotenv(os.path.join(RUNTIME_DIR, '.env'))
BASE_URL = os.environ.get("SERVICEHUB_BASE_URL", "https://www.ccailab.top")
USERNAME = os.environ.get("SERVICEHUB_USERNAME")
PASSTOKEN = os.environ.get("SERVICEHUB_PASSTOKEN")

# ----------------- 降本增效配置 -----------------
# CEO 指令 (Task A.1/A.2): 优先使用豆包 RPA (免费) 抓取文案，停用收费 ASR。
USE_FREE_DOUBAO = True  
# ----------------------------------------------

def fetch_metadata(target_url, page_turns=2):
    """
    第一步：通过 ServiceHub API 获取视频元数据（低成本：8-16 积分）
    """
    print(f"  [1/3] 正在获取元数据 (Page Turns: {page_turns})...")
    endpoint = f"{BASE_URL}/api/video/douyin-data"
    payload = {
        "username": USERNAME,
        "passtoken": PASSTOKEN,
        "url_type": "homepage",
        "url_process_type": "update",
        "raw_url_inputs": target_url,
        "page_turns": page_turns,
    }
    
    resp = requests.post(endpoint, json=payload, timeout=120)
    if resp.status_code != 200:
        print(f"❌ 元数据获取失败: {resp.status_code}")
        return None
    return resp.json()

def save_report(nickname, sec_uid, target_url, data, videos, file_path):
    """
    第三步：落盘 MD 报告
    """
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"# 【Stream 03】抖音竞品雷达 - {nickname}\n\n")
        f.write(f"> **生成时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"> **目标链接**：{target_url}\n")
        f.write(f"> **博主标识**：{sec_uid}\n")
        f.write(f"> **本次消耗积分**：{data.get('recent_deducted_points', 0)} (剩余 {data.get('bonus_points_balance', 0)})\n")
        f.write(f"> **文案模式**：{'豆包 RPA (免费)' if USE_FREE_DOUBAO else 'ASR API (付费)'}\n\n")
        
        f.write("## 📌 核心作品库\n\n")
        
        for idx, item in enumerate(videos):
            f.write(f"### {idx+1}. {item.get('desc', '无标题')}\n")
            f.write(f"- **发布时间**：{item.get('conv_create_time', '未知')}\n")
            
            # 互动数据
            digg = item.get('digg_count', 0)
            collect = item.get('collect_count', 0)
            comment = item.get('comment_count', 0)
            share = item.get('share_count', 0)
            f.write(f"- 📈 **互动数据**：**点赞** {digg} | **收藏** {collect} | **评论** {comment} | **分享** {share}\n")
            
            # 文案 (如果已有缓存)
            ori_text = item.get('video_text_ori', '')
            if not ori_text:
                ori_text = "⚠️ [待执行豆包 RPA 提取]" if USE_FREE_DOUBAO else "<无原始文案>"
            f.write(f"- 📜 **原始文案**：{ori_text}\n")
            
            duration = item.get('duration', 0)
            seconds = duration // 1000 if duration > 1000 else duration
            f.write(f"- **视频长度**：{seconds} 秒\n")
            f.write(f"- 🔗 **分享链接**：[点击前往]({item.get('share_url', '')})\n")
            f.write(f"- 🖼️ **封面图**：\n  ![]({item.get('cover', '')})\n\n")
            f.write("---\n\n")
    print(f"✅ [Archive] 报告初步落盘: {file_path}")

def main_flow(target_url, page_turns=2):
    print(f"\n🎯 开始扫描竞品: {target_url}")
    
    # 1. 获取基础数据
    result = fetch_metadata(target_url, page_turns)
    if not result: return
    
    videos = result.get("videos", [])
    if not videos: return
    
    nickname = videos[0].get("nickname", "未知博主")
    sec_uid = videos[0].get("sec_uid", "未知标识")
    
    # 2. 准备输出文件 (SSoT 统一命名模式: 固化文件名以防重复)
    output_dir = os.path.join(DEEP_SEA_DIR, "养生赛道对标账号")
    os.makedirs(output_dir, exist_ok=True)
    # 移除时间戳与哈希，确保同一个博主永远只更新同一个文件
    file_name = f"【{nickname}】_Douyin全量主页.md"
    file_path = os.path.join(output_dir, file_name)
    
    # 3. 初始落盘 (带任务标记)
    save_report(nickname, sec_uid, target_url, result, videos, file_path)
    
    if USE_FREE_DOUBAO:
        # 这个特殊的标记将提示 Agent 执行下一阶段的浏览器任务
        print(f"\n🚀 [RPA_RELOAD_TRIGGER] 请针对以下报告执行豆包文案补全:")
        print(f"FILE_PATH: {file_path}")
        print(f"VIDEO_COUNT: {len(videos)}")
        # 打印出前 5 个需要处理的 URL 作为探测（为了防止任务过重，正式环境建议分批）
        urls_to_process = [v.get('share_url') for v in videos[:10] if not v.get('video_text_ori')]
        print(f"PENDING_URLS: {json.dumps(urls_to_process)}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="抖音博主主页数据抓取 (Stream 03)")
    parser.add_argument("--url", type=str, help="目标博主主页链接")
    parser.add_argument("--pages", type=int, default=1, help="翻页次数 (每页20条)")
    
    args = parser.parse_args()
    
    if args.url:
        main_flow(args.url, page_turns=args.pages)
    else:
        # 默认测试
        print("💡 [Info] 未提供 --url 参数，将使用默认测试账号...")
        test_url = "https://v.douyin.com/SQZwc-WIHn8/" # 程道中式养生
        main_flow(test_url, page_turns=1)
