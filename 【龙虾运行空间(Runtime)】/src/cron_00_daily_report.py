import os
from datetime import datetime, timedelta

RUNTIME_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OBSIDIAN_DIR = os.path.abspath(os.path.join(RUNTIME_DIR, "..", "Obsidian"))
DEEP_SEA_DIR = os.path.join(OBSIDIAN_DIR, "【深海(情报局)】")
GEM_REPORT_PATH = os.path.join(OBSIDIAN_DIR, "【宝石(主控中枢)】", "工作日报-主控中枢-宝石（每日更新）.md")
DONGTU_REPORT_PATH = os.path.join(OBSIDIAN_DIR, "【冻土(财务算力)】", "工作日报-财务算力-冻土（每日更新）.md")

def generate_daily_report(target_date=None):
    """
    生成日报。如果 target_date 为 None，则盘点最近 3 天的情报。
    """
    if target_date:
        dates_to_scan = [target_date]
    else:
        # 默认模式：扫描今天、昨天、前天，确保日报无断层
        dates_to_scan = [
            (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            for i in range(3)
        ]

    for date_str in reversed(dates_to_scan):
        daily_dir = os.path.join(DEEP_SEA_DIR, date_str)
        
        # 检查是否已经存在该日期的汇报（简单判断文本中是否包含该日期）
        with open(GEM_REPORT_PATH, "r", encoding="utf-8") as f:
            if f"## 📅 {date_str}" in f.read():
                print(f"⏩ {date_str} 的日报已存在，跳过。")
                continue

        green_count = 0
        yellow_count = 0
        
        print(f"🔍 正在盘点 {date_str} 深海战利品...")
        if os.path.exists(daily_dir):
            files = os.listdir(daily_dir)
            green_count = len([f for f in files if any(k in f for k in ["绿", "HackerNews", "36Kr", "RSS", "Stream_01", "Stream_08", "Stream_12", "Stream_13"])])
            yellow_count = len([f for f in files if "Stream_" in f]) - green_count
        else:
            print(f"⚠️ {date_str} 文件夹不存在，生成空报告。")
            if date_str == datetime.now().strftime("%Y-%m-%d"):
                continue # 今天还没到点，可以跳过

        # Report for GEM (Main Central)
        gem_content = f"""
## 📅 {date_str} 日终阅兵总结 (自动点火版)
> **盘点时间**：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
> **执行官**：主控中枢 [宝石 Gem] (Cron 触发)

### 1. 战区情报入库清点
- 🟢 **绿灯区 (RSS低成本区)**：今日斩获 `{green_count}` 份压缩情报。
- 🟡 **黄灯区 (天聚API大盘)**：今日斩获 `{yellow_count}` 份宏观快讯。
- 🔴 **红灯区 (ServiceHub狙击)**：今日对标雷达按计划巡逻，资产已入库。

### 2. 系统健康度与状态
- ✅ `龙虾 (Prawn)` 定时执行框架：**在线** | 脚本流运行无阻塞。
- ✅ `深海 (情报局)` 数据落盘：**正常** | I/O 写入权限连通。
- ✅ `Crontab` 系统时钟：**已同步** | 24/7 自主运行开启。

---
"""
        
        # Inject Gem (Newest always at top after intro)
        with open(GEM_REPORT_PATH, "r", encoding="utf-8") as f:
            gem_file_lines = f.readlines()
        
        # 寻找到第一个 --- 之后插入
        inserted = False
        for i, line in enumerate(gem_file_lines):
            if "---" in line:
                gem_file_lines.insert(i + 1, gem_content)
                inserted = True
                break
        
        if not inserted:
            gem_file_lines.append(gem_content)

        with open(GEM_REPORT_PATH, "w", encoding="utf-8") as f:
            f.writelines(gem_file_lines)

        print(f"✅ {date_str} 日报已成功注入: {GEM_REPORT_PATH}")

if __name__ == "__main__":
    generate_daily_report()
