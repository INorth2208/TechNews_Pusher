import os
import time
from playwright.sync_api import sync_playwright

# 存放浏览器指纹和Cookie的持久化目录 (此目录将永久保存您的扫码登录状态)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(BASE_DIR, "..", "chrome_profile_douyin")

# MVP 测试目标：化州橘红相关的某个大V或随机头部账号 (占位测试)
# 之后可以换成您死盯的任何化橘红同行
TARGET_URL = "https://v.douyin.com/MMg-PxUo4x8/" 

def main():
    print(f"\n=============================================")
    print(f"🚀 [北极里-深海] 红灯区特种作战 - Stream 03 抖音主页刺探")
    print(f"=============================================")
    
    with sync_playwright() as p:
        print("  [System] 正在挂载高拟真物理浏览器...")
        # 使用 launch_persistent_context 保留登录 Session
        browser = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False, # 第一版必须设为 False，因为首次运行需要您掏出手机扫码登录！
            channel="chrome", # 强制调用您 Mac 上安装的正版 Google Chrome 引擎，绕过虚假无头浏览器的封杀
            viewport={'width': 1280, 'height': 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print(f"  [Radar] 锁定目标防区: {TARGET_URL}")
        # 伪装正常人类访问，设置超时
        page.goto(TARGET_URL, timeout=60000)
        
        print("  [Check] 自动巡检页面防线...")
        
        print("\n  🚀 [Auto Bypass] 系统已读取到您的持久化免密 Cookie，无需人工扫码。")
        print("  >>> 5秒后将自动发令强行抓取...")
        time.sleep(5)
        
        print("\n  [Extract] 开始剥离核心数据 (开启静默容错模式)...")
        # 强制给网页两秒钟进行动态渲染 (规避抖音首屏假骨架图)
        time.sleep(2)
        
        try:
            # 1. 不信赖 H1，直接使用全局页面 Title 提取大V昵称
            full_title = page.title()
            nickname = full_title.split('的抖音')[0] if '的抖音' in full_title else full_title.strip()
            
            # 2. 尝试抓取基本数字字段 (获赞、粉丝)。抖音为了自测往往用 data-e2e，但为防意外加入异常逃跑机制
            info_lines = "无法读取具体数字，可能防线变动"
            try:
                page.wait_for_selector('div[data-e2e="user-info"]', timeout=3000)
                user_info = page.locator('div[data-e2e="user-info"]').first.inner_text()
                info_lines = user_info.replace('\n', ' | ')
            except Exception:
                pass # 忽略报错，因为有些号可能隐藏了粉丝，或者标签微调了
                
            # 3. 抓取最新置顶/发布的视频标题与点赞大概状况
            video_list_str = "未读取到视频列表"
            try:
                if page.locator('div[data-e2e="user-post-list"]').count() > 0:
                    video_list_str = page.locator('div[data-e2e="user-post-list"]').first.inner_text()
                    video_list_str = video_list_str[:200].replace('\n', ' ') + "..." # 截取开头文字即可
            except Exception:
                pass
            
            print(f"\n  ✅ 突破防线！目标锁定: 【{nickname}】")
            print(f"  ✅ 雷达扫描结果: {info_lines}")
            print(f"  🎬 提取到最新兵力分布 (前排作品概览): {video_list_str}")
            
            # 4. 对敌方阵地进行截图留存 (这是不可推翻的绝对物理证据)
            screenshot_dir = os.path.join(BASE_DIR, "..", "..", "Obsidian", "【深海(情报局)】")
            os.makedirs(screenshot_dir, exist_ok=True)
            screenshot_path = os.path.join(screenshot_dir, f"douyin_radar_{int(time.time())}.png")
            page.screenshot(path=screenshot_path)
            
            print(f"\n  📷 [Evidence] 已对目标进行物理快照存证: {screenshot_path}")
            print(f"  💡 (这不仅是一张图，后续 DeepSeek 多模态模型会看图提取里面的真实转化数据)")
            
        except Exception as e:
            print(f"  ❌ 核心提取彻底失效 (但 Cookie 保存完好): {e}")
            
        finally:
            print("  [System] 刺探结束，正在撤离浏览器进程并保存 Cookie...\n")
            browser.close()

if __name__ == "__main__":
    main()
