#!/usr/bin/env python3
"""北极里 Stream 21 - 对标账号全量订阅中枢 (Multi-Account Manager) - 2.0 升级版
功能：
1. 绝对路径硬化：适配 Cron/GitHub Actions。
2. 订阅博主视频推送 (Feishu Interactive Card)：复刻 Dashboard 视觉。
3. 智能摘要：集成 Zhipu AI 为推送提供简报。
4. 高保真存档：Obsidian 始终保留 100% 逐字稿原始内容。
"""
import os
import json
import requests
from pathlib import Path
from typing import List, Dict
from datetime import datetime
from dotenv import load_dotenv

# --- 路径硬化 (Absolute Paths) ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RUNTIME_DIR = os.path.dirname(SCRIPT_DIR)
OBSIDIAN_DIR = os.path.abspath(os.path.join(RUNTIME_DIR, "..", "Obsidian"))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "utils", "competitor_config.json")
DOTENV_PATH = os.path.join(RUNTIME_DIR, ".env")

load_dotenv(DOTENV_PATH)

# --- 环境校验 ---
BASE_URL = os.getenv("SERVICEHUB_BASE_URL", "https://www.ccailab.top")
USERNAME = os.getenv("SERVICEHUB_USERNAME")
PASSTOKEN = os.getenv("SERVICEHUB_PASSTOKEN")
FEISHU_WEBHOOK = os.getenv("FEISHU_WEBHOOK")
ZHIPU_API_KEY = os.getenv("ZHIPU_API_KEY")

def get_zhipu_summary(text: str) -> str:
    """使用智能摘要引擎 (GLM-4-flash) 生成 150 字精简摘要"""
    if not ZHIPU_API_KEY or not text or len(text) < 100:
        return text[:300] + "..." if text else "暂无文案提取"
    
    endpoint = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    headers = {"Authorization": f"Bearer {ZHIPU_API_KEY}"}
    payload = {
        "model": "glm-4-flash",
        "messages": [
            {"role": "system", "content": "你是一个资深情报分析员。请将以下视频逐字稿提炼为150字以内的“内容精报”，突出核心知识点或槽点。保持专业、干炼。"},
            {"role": "user", "content": text}
        ],
        "temperature": 0.1
    }
    try:
        resp = requests.post(endpoint, json=payload, headers=headers, timeout=30)
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"]
    except: pass
    return text[:200] + "..."

def send_feishu_card(name: str, video: Dict, summary: str):
    """发送飞书互动卡片 (Interactive Card)"""
    if not FEISHU_WEBHOOK: return
    
    today_str = datetime.now().strftime("%Y-%m-%d")
    publish_time = video.get('conv_create_time', '未知')
    duration_sec = int(video.get('duration', 0) / 1000)
    duration_fmt = f"{duration_sec // 60}:{duration_sec % 60:02d}"
    
    # 互动数据映射
    metrics = (f"👍 点赞: {vid_val(video, 'digg_count')} | "
               f"⭐ 收藏: {vid_val(video, 'collect_count')} | "
               f"💬 评论: {vid_val(video, 'comment_count')} | "
               f"📥 分享: {vid_val(video, 'share_count')}")

    card = {
        "config": {"wide_screen_mode": True},
        "header": {
            "template": "blue",
            "title": {"tag": "plain_text", "content": f"[{today_str}] 订阅博主视频推送"}
        },
        "elements": [
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"📺 **标题**：{video.get('desc', '无标题')}\n👤 **作者**：{name}\n⏰ **发布时间**：{publish_time}\n⏱️ **视频时长**：{duration_fmt}"
                }
            },
            {"tag": "hr"},
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"📊 **互动数据**：\n{metrics}"
                }
            },
            {"tag": "hr"},
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"📋 **文案摘要**：\n{summary}"
                }
            },
            {
                "tag": "action",
                "actions": [
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": "🎥 查看原视频"},
                        "type": "primary",
                        "url": video.get('share_url', '')
                    }
                ]
            }
        ]
    }
    
    payload = {"msg_type": "interactive", "card": card}
    requests.post(FEISHU_WEBHOOK, json=payload, timeout=10)

def vid_val(v, key):
    val = v.get(key, 0)
    return f"{val:,}" if isinstance(val, int) else val

def format_md_section(videos: List[Dict]) -> str:
    """生成 Obsidian 标准排版的作品库"""
    lines = ["## 📌 核心作品库", ""]
    for idx, vid in enumerate(videos, 1):
        lines.append(f"### {idx}. {vid.get('desc', '无标题')}")
        lines.append(f"- **发布时间**：{vid.get('conv_create_time', '未知')}")
        lines.append(f"- 📈 **互动数据**：**点赞** {vid_val(vid, 'digg_count')} | **收藏** {vid_val(vid, 'collect_count')} | **评论** {vid_val(vid, 'comment_count')} | **分享** {vid_val(vid, 'share_count')}")
        
        # Obsidian 必须保留 100% 逐字稿原始内容
        ori_text = vid.get('video_text_ori') or "⚠️ [待执行文案提取]"
        lines.append(f"- 📜 **原始文案**：\n{ori_text}")
        lines.append(f"- **视频长度**：{int(vid.get('duration', 0)/1000)} 秒")
        lines.append(f"- 🔗 **分享链接**：[点击前往]({vid.get('share_url', '#')})")
        lines.append(f"- 🖼️ **封面图**：\n  ![]({vid.get('cover', '')})")
        lines.append("\n---")
    return "\n".join(lines)

def update_obsidian(md_path: str, new_section: str):
    if not os.path.isabs(md_path):
        md_path = os.path.abspath(md_path)
    p = Path(md_path)
    if not p.is_file(): return
    
    content = p.read_text(encoding="utf-8")
    header = "## 📌 核心作品库"
    if header in content:
        parts = content.split(header)
        new_content = parts[0].rstrip() + "\n\n" + new_section + "\n"
    else:
        new_content = content.rstrip() + "\n\n" + new_section + "\n"
    p.write_text(new_content.strip() + "\n", encoding="utf-8")

def main():
    print(f"DEBUG: SCRIPT_DIR={SCRIPT_DIR}")
    print(f"DEBUG: CONFIG_PATH={CONFIG_PATH}")
    if not os.path.exists(CONFIG_PATH):
        print(f"❌ 配置文件缺失: {CONFIG_PATH}")
        return

    print("DEBUG: Reading config file...")
    config_text = Path(CONFIG_PATH).read_text()
    print(f"DEBUG: Config text length={len(config_text)}")
    accounts = json.loads(config_text)
    print(f"\n🚀 [北极里-红区] 启动巡检 (L4 v2.0)，共 {len(accounts)} 个对标账号...")
    
    for acc in accounts:
        name = acc["name"]
        print(f"🔍 正在巡逻: {name} (URL: {BASE_URL})")
        
        # 1. 获取最新视频 (Metadata Check) via Curl
        payload = {
            "username": USERNAME, "passtoken": PASSTOKEN,
            "url_type": "homepage", "url_process_type": "update",
            "raw_url_inputs": acc["url"], "page_turns": 0
        }
        print(f"DEBUG: Starting Curl request to {BASE_URL}...")
        data = call_servicehub_curl("/api/video/douyin-data", payload)
        videos = data.get("videos", [])
        print(f"DEBUG: Fetched {len(videos)} videos.")
        
        if not videos: 
            print(f"DEBUG: No videos returned by API or request failed. Response: {data}")
            continue
        
        # 2. 差异对比检测新作品
        print("DEBUG: Checking cache...")
        # 强制绝对路径缓存
        cache_rel = acc.get("cache_path", f".cache/{name}_last_videos.json")
        cache_file = Path(os.path.join(RUNTIME_DIR, cache_rel))
        cached_ids = set()
        if cache_file.exists():
            cached_ids = set(json.loads(cache_file.read_text()))
        
        new_vids = [v for v in videos if v["aweme_id"] not in cached_ids]
        
        # 3. 针对新作品执行情报加工 (Paid ASR + LLM Summary + Feishu Card)
        if new_vids:
            print(f"  🔔 发现 {len(new_vids)} 条新作品，开始执行情报深挖 (本次测试仅限前3条)...")
            for i, vid in enumerate(new_vids[:3], 1):
                print(f"    [Processing {i}/3] {vid.get('desc', '无标题')[:20]}...")
                # 获取 ASR (Paid) via Curl
                asr_payload = {"username": USERNAME, "passtoken": PASSTOKEN, "aweme_ids": [vid["aweme_id"]]}
                try:
                    asr_data = call_servicehub_curl("/api/video/douyin-text-ori", asr_payload)
                    res = asr_data.get("data", {}).get("results", [{}])[0]
                    vid["video_text_ori"] = res.get("video_text_ori")
                except: pass
                
                # 生成简报摘要
                summary = get_zhipu_summary(vid.get("video_text_ori"))
                # 发送推送
                send_feishu_card(name, vid, summary)
            
            # 更新缓存
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(json.dumps([v["aweme_id"] for v in videos], indent=2))
        
        # 4. 更新 Obsidian (SSoT)
        print(f"DEBUG: Final update to Obsidian for {name}...")
        update_obsidian(acc["md_path"], format_md_section(videos))
        print(f"  ✅ {name} 数据已归并至主情报站。\n")

if __name__ == "__main__":
    main()
