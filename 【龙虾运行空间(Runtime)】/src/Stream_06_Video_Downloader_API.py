import os
import requests
import json
from datetime import datetime

RUNTIME_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOWNLOAD_DIR = os.path.join(RUNTIME_DIR, "..", "Obsidian", "【深海(情报局)】", "行业爆款素材下载")

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def download_by_play_addr(play_addr, filename):
    print(f"  [API-Downloader] 正在获取资源: {filename}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    try:
        # 很多时候 play_addr 需要处理重定向
        resp = requests.get(play_addr, headers=headers, stream=True, allow_redirects=True, timeout=30)
        if resp.status_code == 200:
            complete_path = os.path.join(DOWNLOAD_DIR, filename)
            with open(complete_path, 'wb') as f:
                for chunk in resp.iter_content(chunk_size=1024*1024):
                    if chunk:
                        f.write(chunk)
            print(f"  ✅ [Complete] {filename}")
            return True
        else:
            print(f"  ❌ [Error] 状态码: {resp.status_code}")
            return False
    except Exception as e:
        print(f"  ⚠️ [Exception] {str(e)}")
        return False

def batch_download_from_results(videos):
    print(f"\n🚀 [北极里-深海] 启动 API 模式云端下载器 (全量加速中...)")
    for v in videos:
        play_addr = v.get('play_addr')
        if not play_addr:
            print(f"  ⚠️ 跳过 {v.get('nickname')}: 无播放地址")
            continue
            
        title = v.get('desc', '无标题')
        safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '_')]).rstrip()[:30]
        filename = f"{v.get('conv_create_time', '000000')}_{v.get('nickname')}_{safe_title}.mp4"
        
        download_by_play_addr(play_addr, filename)

if __name__ == "__main__":
    # 示例测试
    test_v = {
        "play_addr": "https://api-play-hl.amemv.com/aweme/v1/play/?video_id=v0200fg10000d72jp7fog65t5p4brp60&line=0&file_id=b04ade19ed4c42898ab467296cef68ed&sign=6c6c207b0a6a7bd4307be791b4800f59&is_play_url=1&source=PackSourceEnum_SEARCH",
        "nickname": "化州橘红小许",
        "desc": "测试视频",
        "conv_create_time": "260327"
    }
    batch_download_from_results([test_v])
