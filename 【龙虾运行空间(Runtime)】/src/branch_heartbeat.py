import os
import requests
import json
import datetime
import socket

# --- 环境变量 ---
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK")

def send_heartbeat():
    """
    发送生产节点在线心跳至飞书，增加系统透明度。
    """
    if not FEISHU_WEBHOOK:
        print("❌ 未发现 FEISHU_WEBHOOK 环境参数")
        return

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hostname = socket.gethostname()
    
    # 模拟获取当前节点 IP (外网)
    try:
        public_ip = requests.get("https://ifconfig.me", timeout=5).text.strip()
    except:
        public_ip = "Unknown"

    title = "🛰️ 北极里生产节点 (Branch) 在线报告"
    content = (
        f"**节点状态**：🟢 正常运行中\n"
        f"**汇报时间**：{now}\n"
        f"**物理机器**：{hostname}\n"
        f"**出口 IP**：{public_ip}\n"
        f"\n---\n"
        f"💡 *今日自动化任务（情报采集、选题池、保洁）已按计划进入挂机序列。*"
    )

    payload = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {"tag": "plain_text", "content": title},
                "template": "green"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {"tag": "lark_md", "content": content}
                }
            ]
        }
    }

    try:
        resp = requests.post(FEISHU_WEBHOOK, json=payload, timeout=10)
        if resp.status_code == 200:
            print(f"✅ 心跳已发送: {now}")
        else:
            print(f"❌ 心跳发送失败: {resp.text}")
    except Exception as e:
        print(f"❌ 网络异常: {e}")

if __name__ == "__main__":
    send_heartbeat()
