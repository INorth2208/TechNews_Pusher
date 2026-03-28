import os
import re
import requests
import json
from dotenv import load_dotenv

RUNTIME_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(RUNTIME_DIR, '.env'))

BASE_URL = os.environ.get("SERVICEHUB_BASE_URL", "https://www.ccailab.top")
USERNAME = os.environ.get("SERVICEHUB_USERNAME")
PASSTOKEN = os.environ.get("SERVICEHUB_PASSTOKEN")

def get_asr_text(video_url):
    endpoint = f"{BASE_URL}/api/video/douyin-text-ori?platform=douyin"
    payload = {
        "username": USERNAME,
        "passtoken": PASSTOKEN,
        "video_url": video_url
    }
    try:
        # 增加日志打印以确认调用
        resp = requests.post(endpoint, json=payload, timeout=60)
        if resp.status_code == 200:
            return resp.json().get("text", "")
        else:
            print(f"      ❌ API Error: {resp.status_code}")
            return None
    except Exception as e:
        print(f"      ❌ Exception: {str(e)}")
        return None

def backfill_md_file(file_path):
    print(f"  [Backfill] 正在扫描: {os.path.basename(file_path)}")
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    updated = False
    current_video_url = None
    target_line_idx = -1

    new_lines = []
    for i, line in enumerate(lines):
        # 记录待填充行
        if "- 📜 **原始文案**：" in line and ("⚠️" in line or "待执行" in line):
            target_line_idx = i
            
        # 寻找对应的链接
        if "- 🔗 **分享链接**：" in line:
            url_match = re.search(r"\]\((.*?)\)", line)
            if url_match and target_line_idx != -1:
                video_url = url_match.group(1).strip()
                print(f"    🚀 正在处理: {video_url[:40]}...")
                asr_text = get_asr_text(video_url)
                if asr_text:
                    # 更新之前的行
                    lines[target_line_idx] = f"- 📜 **原始文案**：{asr_text}\n"
                    updated = True
                target_line_idx = -1 # 重置

    if updated:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"    ✅ 已保存更新")

if __name__ == "__main__":
    target_dir = os.path.join(RUNTIME_DIR, "..", "Obsidian", "【深海(情报局)】", "养生赛道对标账号")
    for fname in os.listdir(target_dir):
        if fname.endswith(".md") and "【" in fname:
            backfill_md_file(os.path.join(target_dir, fname))
