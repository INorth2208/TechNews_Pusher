#!/usr/bin/env python3
import re
import os
import subprocess

# --- 配置 ---
# 动态路径适配 (Relative Paths)
UTILS_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(UTILS_DIR)
RUNTIME_DIR = os.path.dirname(SRC_DIR)
PROJECT_ROOT = os.path.dirname(RUNTIME_DIR)
OBSIDIAN_DIR = os.path.join(PROJECT_ROOT, "Obsidian")
LAUNCHPAD_FILE = os.path.join(OBSIDIAN_DIR, "【宝石(主控中枢)】/L4全自动_Cron定时发射井.md")
CRON_MARKER_START = "# --- BEIJILI L4 LAUNCHPAD START ---"
CRON_MARKER_END = "# --- BEIJILI L4 LAUNCHPAD END ---"

def get_current_crontab():
    try:
        data = subprocess.check_output(["crontab", "-l"], stderr=subprocess.STDOUT)
        return data.decode("utf-8")
    except subprocess.CalledProcessError:
        return ""

def set_crontab(content):
    process = subprocess.Popen(["crontab", "-"], stdin=subprocess.PIPE)
    process.communicate(input=content.encode("utf-8"))

def parse_launchpad():
    if not os.path.exists(LAUNCHPAD_FILE):
        print(f"❌ 未找到发射井文档: {LAUNCHPAD_FILE}")
        return []
    
    with open(LAUNCHPAD_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 匹配模式: - [ ] **HH:MM** 🟢 执行 `python3 src/filename.py`
    # 或者是 - [x] **HH:MM** ...
    pattern = r"- \[[x ]\] \*\*(?P<time>\d{2}:\d{2})\*\* .*? 执行 `(?P<cmd>.*?)`"
    matches = re.finditer(pattern, content)
    
    cron_lines = []
    for m in matches:
        time_str = m.group("time")
        cmd = m.group("cmd")
        hour, minute = time_str.split(":")
        
        # 转换为 absolute path 并添加 log 记录
        # 假设 cmd 类似于 "python3 src/fetch_green_zone_rss.py"
        abs_cmd = cmd.replace("python3 src/", f"/usr/bin/python3 {RUNTIME_DIR}/src/")
        # 如果 cmd 是执行脚本，加上 cwd
        cron_line = f"{minute} {hour} * * * cd {RUNTIME_DIR} && {abs_cmd} >> {RUNTIME_DIR}/logs/cron.log 2>&1"
        cron_lines.append(cron_line)
        
    return cron_lines

def main():
    print(f"🔄 启动北极里定时任务同步 (Observation -> Crontab)")
    cron_lines = parse_launchpad()
    if not cron_lines:
        print("💡 未发现待同步的任务。")
        return

    current_cron = get_current_crontab()
    
    # 清理旧标记
    if CRON_MARKER_START in current_cron and CRON_MARKER_END in current_cron:
        regex = rf"{re.escape(CRON_MARKER_START)}.*?{re.escape(CRON_MARKER_END)}"
        current_cron = re.sub(regex, "", current_cron, flags=re.DOTALL)
    
    # 构造新内容
    new_beijili_section = f"\n{CRON_MARKER_START}\n" + "\n".join(cron_lines) + f"\n{CRON_MARKER_END}\n"
    final_cron = current_cron.strip() + new_beijili_section
    
    set_crontab(final_cron)
    print(f"✅ 同步成功！已部署 {len(cron_lines)} 个自动化管线。")
    print("可以使用 `crontab -l` 查验。")

if __name__ == "__main__":
    main()
