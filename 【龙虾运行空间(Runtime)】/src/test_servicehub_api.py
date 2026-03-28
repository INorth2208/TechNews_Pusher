import os
import requests
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# 已经从 ccapi 文档获取了真实的生产环境 Base URL
BASE_URL = "https://www.ccailab.top" 

# 测试目标
TARGET_URL = "https://v.douyin.com/MMg-PxUo4x8/"

# 从 .env 中安全加载鉴权信息
USERNAME = os.environ.get("SERVICEHUB_USERNAME")
PASSTOKEN = os.environ.get("SERVICEHUB_PASSTOKEN")

def test_douyin_api():
    endpoint = f"{BASE_URL}/api/video/douyin-data?platform=douyin"
    
    payload = {
        "username": USERNAME,
        "passtoken": PASSTOKEN,
        "url_type": "homepage",
        "url_process_type": "update",
        "raw_url_inputs": TARGET_URL,
        "page_turns": 1,
        "platform": "douyin"
    }
    
    print("=============================================")
    print("⚡️ [北极里-深海] 调用定制 ServiceHub 插件 API")
    print("=============================================")
    print(f"🚀 [Request] POST {endpoint}")
    print(f"📦 [Payload] {payload}")
    
    try:
        response = requests.post(endpoint, json=payload, timeout=60)
        print(f"\n✅ [HTTP Status]: {response.status_code}")
        
        try:
            data = response.json()
            print("\n📊 [API Response Data]:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        except json.JSONDecodeError:
            print("\n⚠️ [Error]: 返回的不是合法的 JSON")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("\n❌ [Connection Error]: 无法连接到服务器。")
        print(f"   请问 CEO，您的 ServiceHub 后端目前运行在哪个 IP / 端口 或 域名上？(当前测试的是 {BASE_URL})")
    except Exception as e:
        print(f"\n⚠️ [Exception]: {str(e)}")

if __name__ == "__main__":
    test_douyin_api()
