"""
proxy_config.py
北极里 · 网络代理配置中心
用于解决 CEO 移动办公导致的 IP 变化问题。
配置完成后，requests 将通过此代理发出，从而让微信后台看到固定的 IP。
"""

import os

# ── 代理配置 ────────────────────────────────────────────────────────────────
# 请在 .env 中设置以下变量，或者直接在此处填入。
# 示例：HTTP_PROXY="http://user:password@proxy_host:port"

def get_proxies():
    """返回 requests 格式的 proxies 字典"""
    # 优先从环境变量或 .env 读取
    # 注意：如果使用 .env，需确保 load_env() 已在主程序调用
    http_proxy = os.getenv('WECHAT_PROXY_URL', '')
    
    if not http_proxy:
        # 如果没有配置代理，返回 None，requests 将直连
        return None
    
    return {
        "http": http_proxy,
        "https": http_proxy,
    }

if __name__ == "__main__":
    # 测试代码
    p = get_proxies()
    if p:
        print(f"✅ 已配置代理: {p['http']}")
    else:
        print("ℹ️  未检测到代理配置，将使用直连。")
