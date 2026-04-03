#!/bin/bash
# 北极里 (BeiJiLi) 自动化同步泵 v2.0
# 功能：一键拉取云端情报，带进度条与载荷审计

set -e
cd "$(dirname "$0")"

# --- UI 辅助函数 ---
function draw_progress() {
    local duration=$1
    local width=40
    local progress=0
    echo -n "⏬ [同步中] "
    while [ $progress -le $width ]; do
        echo -ne "\r⏬ [同步中] ["
        for ((i=0; i<progress; i++)); do echo -n "■"; done
        for ((i=progress; i<width; i++)); do echo -n " "; done
        echo -n "] $((progress * 100 / width))%"
        sleep 0.05
        ((progress++))
    done
    echo ""
}

echo "=========================================="
echo "🛡️  北极里 (BeiJiLi) 自动化同步泵 v2.0"
echo "=========================================="

# 尝试同步
echo "🔄 正在对接 GitHub 卫星信号..."
git add . >/dev/null 2>&1
git stash push -m "Sync-Protection" >/dev/null 2>&1

# 模拟进度条增强视觉反馈
draw_progress 2

# 执行真实同步
sync_output=$(git pull --rebase origin main 2>&1)
echo "$sync_output"

git stash pop >/dev/null 2>&1 || true

# --- 载荷审计 (Payload Audit v2.1) ---
# 自动识别今日与昨日，解决凌晨使用时的“盲区”
TODAY=$(date +%Y-%m-%d)
YESTERDAY=$(date -v-1d +%Y-%m-%d 2>/dev/null || date --date="yesterday" +%Y-%m-%d)

echo ""
echo "🧩 [载荷审计] 近 48h 情报状态扫描:"

function check_payload() {
    local target_date=$1
    local label=$2
    local dir="Obsidian/【深海(情报局)】/$target_date"
    if [ -d "$dir" ] && [ "$(ls -A "$dir" 2>/dev/null)" ]; then
        local count=$(ls "$dir" | wc -l | xargs)
        echo "🟢 $label ($target_date)：已就绪 ($count 份流文件)"
    else
        echo "🔴 $label ($target_date)：离线"
    fi
}

check_payload "$YESTERDAY" "昨日阶段"
check_payload "$TODAY" "今日阶段"

echo ""
if [ ! -d "Obsidian/【深海(情报局)】/$YESTERDAY" ] && [ ! -d "Obsidian/【深海(情报局)】/$TODAY" ]; then
    echo "💡 建议：GitHub 卫星可能尚未完成收割，请 10 分钟后重试。"
fi
echo "=========================================="
read -p "按任意键退出控制台..."
