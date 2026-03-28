#!/usr/bin/env python3
"""Stream 21 – 对标账号实时订阅（阿煜）- 排版优化版

功能概述:
1️⃣ 使用 ServiceHub `/api/video/douyin-data`（`update` 模式）抓取视频元数据。
2️⃣ 若元数据中缺失原始文案，自动调用 `/api/video/douyin-text-ori` (ASR) 补全。
3️⃣ 将所有 103 条视频按统一排版（元数据 + 原始文案）重写进入 Obsidian MD。
4️⃣ 维护本地缓存，发现新视频时通过 Feishu 发送通知。
"""
import os
import json
import requests
from pathlib import Path
from typing import List, Dict

# ------------------- 配置 -------------------
ACCOUNT_NAME = "阿煜"
HOME_URL = "https://v.douyin.com/-lgKBdlTTdQ/"
MD_PATH = Path("Obsidian/【深海(情报局)】/养生赛道对标账号/【阿煜】_Stream03_Douyin主页_260326.md")
CACHE_PATH = Path(".cache/ayue_last_videos.json")
FEISHU_WEBHOOK = os.getenv("FEISHU_WEBHOOK")
# --------------------------------------------

BASE_URL = os.getenv("SERVICEHUB_BASE_URL", "https://www.ccailab.top")
USERNAME = os.getenv("SERVICEHUB_USERNAME")
PASSTOKEN = os.getenv("SERVICEHUB_PASSTOKEN")

def fetch_all_videos() -> List[Dict]:
    """抓取主页视频（page_turns=0 表示全量）"""
    payload = {
        "username": USERNAME,
        "passtoken": PASSTOKEN,
        "url_type": "homepage",
        "url_process_type": "update",
        "raw_url_inputs": HOME_URL,
        "page_turns": 0,
    }
    print(f"正在从 {HOME_URL} 抓取视频列表...")
    resp = requests.post(f"{BASE_URL}/api/video/douyin-data", json=payload)
    resp.raise_for_status()
    data = resp.json()
    return data.get("videos", [])

def enrich_asr_only(videos: List[Dict]) -> List[Dict]:
    """仅补全原始文案 (ASR)"""
    missing_ori_ids = [v["aweme_id"] for v in videos if not v.get("video_text_ori")]
    if missing_ori_ids:
        print(f"正在为 {len(missing_ori_ids)} 条视频执行 ASR 识别...")
        batch_size = 10
        for i in range(0, len(missing_ori_ids), batch_size):
            batch = missing_ori_ids[i:i+batch_size]
            payload = {"username": USERNAME, "passtoken": PASSTOKEN, "aweme_ids": batch}
            try:
                resp = requests.post(f"{BASE_URL}/api/video/douyin-text-ori", json=payload, timeout=120)
                if resp.status_code == 200:
                    results = resp.json().get("data", {}).get("results", [])
                    res_map = {r["aweme_id"]: r.get("video_text_ori") for r in results if r.get("success")}
                    for v in videos:
                        if v["aweme_id"] in res_map:
                            v["video_text_ori"] = res_map[v["aweme_id"]]
            except Exception as e:
                print(f"ASR 请求异常: {e}")
    return videos

def format_video_list(videos: List[Dict]) -> str:
    """生成统一的视频列表排版"""
    lines = ["## 📌 核心作品库", ""]
    for idx, vid in enumerate(videos, 1):
        lines.append(f"### {idx}. {vid.get('desc', '无标题')}")
        lines.append(f"- **发布时间**：{vid.get('conv_create_time', '未知')}")
        
        # 互动数据与原始文案整合
        digg = vid.get('digg_count', 0)
        collect = vid.get('collect_count', 0)
        comment = vid.get('comment_count', 0)
        share = vid.get('share_count', 0)
        lines.append(f"- 📈 **互动数据**：**点赞** {digg} | **收藏** {collect} | **评论** {comment} | **分享** {share}")
        
        ori_text = vid.get('video_text_ori') or "<无文案数据>"
        lines.append(f"- 📜 **原始文案**：{ori_text}")
        
        lines.append(f"- **视频长度**：{int(vid.get('duration', 0)/1000)} 秒")
        lines.append(f"- 🔗 **分享链接**：[点击前往]({vid.get('share_url', '#')})")
        lines.append(f"- 🖼️ **封面图**：\n  ![]({vid.get('cover', '')})")
        lines.append("\n---")
    return "\n".join(lines)

def insert_or_replace_video_library(md_content: str, new_list_section: str) -> str:
    """替换原有的作品库部分，并移除旧的文案汇总部分"""
    target_header = "## 📌 核心作品库"
    transcript_header = "## 📄 文案汇总"
    
    # 1. 先彻底移除可能存在的旧文案汇总部分及其后的所有内容（假设它是最后的）
    if transcript_header in md_content:
        md_content = md_content.split(transcript_header)[0]
    
    # 2. 替换或追加核心作品库
    if target_header in md_content:
        parts = md_content.split(target_header)
        before = parts[0]
        # 寻找作品库之后的下一个二级标题 (如果存在)
        after = parts[1]
        next_h2 = after.find("\n## ")
        remaining = after[next_h2:] if next_h2 != -1 else ""
        return before.rstrip() + "\n\n" + new_list_section + "\n" + remaining
    else:
        return md_content.rstrip() + "\n\n" + new_list_section + "\n"

def load_cache() -> List[str]:
    if CACHE_PATH.is_file():
        try: return json.loads(CACHE_PATH.read_text())
        except: return []
    return []

def save_cache(video_ids: List[str]):
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(video_ids, ensure_ascii=False, indent=2))

def send_feishu_notification(new_videos: List[Dict]):
    if not FEISHU_WEBHOOK: return
    for vid in new_videos:
        msg = (f"🔔 *阿煜作品更新*\n"
               f"标题: {vid.get('desc', '无')}\n"
               f"文案: {vid.get('video_text_ori', '（待抓取）')[:100]}...\n"
               f"链接: {vid.get('share_url', '#')}")
        requests.post(FEISHU_WEBHOOK, json={"msg_type": "text", "content": {"text": msg}})

def main():
    if not USERNAME or not PASSTOKEN:
        raise EnvironmentError("请设置环境变量")
    
    videos = fetch_all_videos()
    if not videos: return

    # 深度补全 ASR (如果之前有漏掉的)
    videos = enrich_asr_only(videos)
    
    current_ids = [v["aweme_id"] for v in videos]
    cached_ids = load_cache()
    new_videos = [v for v in videos if v["aweme_id"] not in cached_ids]
    if new_videos:
        send_feishu_notification(new_videos)
    save_cache(current_ids)
    
    if MD_PATH.is_file():
        content = MD_PATH.read_text(encoding="utf-8")
        new_content = insert_or_replace_video_library(content, format_video_list(videos))
        MD_PATH.write_text(new_content.strip() + "\n", encoding="utf-8")
        print(f"已成功重构 {len(videos)} 条视频的排版并更新至 {MD_PATH}")

if __name__ == "__main__":
    main()
