#!/usr/bin/env python3
"""北极里 Stream 21 - 对标账号全量订阅中枢 (Multi-Account Manager)
功能：
1. 批量巡检 `src/utils/competitor_config.json` 中的所有账号。
2. 自动同步 ServiceHub 最新数据，补全 ASR 文案。
3. 发现新视频时触发飞书通知。
4. 自动持久化至各自的 Obsidian 情报文件。
"""
import os
import json
import requests
from pathlib import Path
from typing import List, Dict
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# --- 环境校验 ---
BASE_URL = os.getenv("SERVICEHUB_BASE_URL", "https://www.ccailab.top")
USERNAME = os.getenv("SERVICEHUB_USERNAME")
PASSTOKEN = os.getenv("SERVICEHUB_PASSTOKEN")
FEISHU_WEBHOOK = os.getenv("FEISHU_WEBHOOK")
CONFIG_PATH = Path("src/utils/competitor_config.json")

def fetch_videos(account_url: str) -> List[Dict]:
    """从 ServiceHub 抓取指定账号的最新视频"""
    payload = {
        "username": USERNAME,
        "passtoken": PASSTOKEN,
        "url_type": "homepage",
        "url_process_type": "update",
        "raw_url_inputs": account_url,
        "page_turns": 0,
    }
    try:
        resp = requests.post(f"{BASE_URL}/api/video/douyin-data", json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json().get("videos", [])
    except Exception as e:
        print(f"  [Error] 抓取失败 ({account_url}): {e}")
        return []

def enrich_asr(videos: List[Dict]) -> List[Dict]:
    """补全缺失的 ASR 文案"""
    missing_ids = [v["aweme_id"] for v in videos if not v.get("video_text_ori")]
    if not missing_ids: return videos
    
    print(f"  [ASR] 正在为 {len(missing_ids)} 条视频补全文案...")
    batch_size = 10
    for i in range(0, len(missing_ids), batch_size):
        batch = missing_ids[i:i+batch_size]
        payload = {"username": USERNAME, "passtoken": PASSTOKEN, "aweme_ids": batch}
        try:
            resp = requests.post(f"{BASE_URL}/api/video/douyin-text-ori", json=payload, timeout=120)
            if resp.status_code == 200:
                results = resp.json().get("data", {}).get("results", [])
                res_map = {r["aweme_id"]: r.get("video_text_ori") for r in results if r.get("success")}
                for v in videos:
                    if v["aweme_id"] in res_map:
                        v["video_text_ori"] = res_map[v["aweme_id"]]
        except Exception: pass
    return videos

def format_md_section(videos: List[Dict]) -> str:
    """生成作品库 Markdown 块"""
    lines = ["## 📌 核心作品库", ""]
    for idx, vid in enumerate(videos, 1):
        lines.append(f"### {idx}. {vid.get('desc', '无标题')}")
        lines.append(f"- **发布时间**：{vid.get('conv_create_time', '未知')}")
        lines.append(f"- 📈 **互动数据**：**点赞** {vid.get('digg_count', 0)} | **收藏** {vid.get('collect_count', 0)} | **评论** {vid.get('comment_count', 0)} | **分享** {vid.get('share_count', 0)}")
        
        # 优先展示已有的 ASR，若无则留空记录 (手动补 RPA)
        ori_text = vid.get('video_text_ori') or "⚠️ [待执行豆包 RPA 提取]"
        lines.append(f"- 📜 **原始文案**：{ori_text}")
        lines.append(f"- **视频长度**：{int(vid.get('duration', 0)/1000)} 秒")
        lines.append(f"- 🔗 **分享链接**：[点击前往]({vid.get('share_url', '#')})")
        lines.append(f"- 🖼️ **封面图**：\n  ![]({vid.get('cover', '')})")
        lines.append("\n---")
    return "\n".join(lines)

def update_obsidian(md_path: str, new_section: str):
    """更新 Obsidian MD 文件内容"""
    p = Path(md_path)
    if not p.is_file(): 
        print(f"  [Warning] 文件不存在: {md_path}")
        return
    
    content = p.read_text(encoding="utf-8")
    header = "## 📌 核心作品库"
    if header in content:
        parts = content.split(header)
        before = parts[0].rstrip()
        after = parts[1]
        next_h2 = after.find("\n## ")
        remaining = after[next_h2:] if next_h2 != -1 else ""
        new_content = before + "\n\n" + new_section + "\n" + remaining
    else:
        new_content = content.rstrip() + "\n\n" + new_section + "\n"
    
    p.write_text(new_content.strip() + "\n", encoding="utf-8")

def main():
    if not CONFIG_PATH.exists():
        print("❌ 配置文件缺失。")
        return

    accounts = json.loads(CONFIG_PATH.read_text())
    print(f"\n🚀 [北极里-红区] 启动巡检，共 {len(accounts)} 个对标账号...")
    
    for acc in accounts:
        name = acc["name"]
        print(f"🔍 正在巡逻: {name}")
        
        videos = fetch_videos(acc["url"])
        if not videos: continue
        
        # 补全新视频的 ASR (如果有免费需求可跳过，此处保留 ServiceHub 补全逻辑)
        videos = enrich_asr(videos)
        
        # 缓存与通知 (New Video Detection)
        cache_file = Path(acc["cache_path"])
        cached_ids = set()
        if cache_file.exists():
            cached_ids = set(json.loads(cache_file.read_text()))
        
        current_ids = [v["aweme_id"] for v in videos]
        new_vids = [v for v in videos if v["aweme_id"] not in cached_ids]
        
        if new_vids and FEISHU_WEBHOOK:
            print(f"  🔔 发现 {len(new_vids)} 条新作品，正在推送飞书...")
            for v in new_vids:
                msg = f"🆕 *{name}* 有更新！\n标题: {v.get('desc')}\n链接: {v.get('share_url')}"
                requests.post(FEISHU_WEBHOOK, json={"msg_type": "text", "content": {"text": msg}})
        
        # 更新缓存
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(current_ids, ensure_ascii=False, indent=2))
        
        # 更新 Obsidian
        update_obsidian(acc["md_path"], format_md_section(videos))
        print(f"  ✅ {name} 数据已同步至 Obsidian。\n")

if __name__ == "__main__":
    main()
