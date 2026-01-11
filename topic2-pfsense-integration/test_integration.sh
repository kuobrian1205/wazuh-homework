#!/bin/bash
# 測試腳本 - 驗證 pfSense 與 Wazuh 整合

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "========================================="
echo "pfSense + Wazuh 整合測試"
echo "========================================="

# 測試 1: 檢查 rsyslog 狀態
echo -e "\n${YELLOW}[測試 1] 檢查 rsyslog 狀態...${NC}"
if systemctl is-active --quiet rsyslog; then
    echo -e "${GREEN}✓ rsyslog 運行中${NC}"
else
    echo -e "${RED}✗ rsyslog 未運行${NC}"
fi

# 測試 2: 檢查日誌文件
echo -e "\n${YELLOW}[測試 2] 檢查 pfSense 日誌文件...${NC}"
LOG_FILES=$(ls /var/log/pfsense*.log 2>/dev/null | wc -l)
if [ "$LOG_FILES" -gt 0 ]; then
    echo -e "${GREEN}✓ 找到 $LOG_FILES 個 pfSense 日誌文件${NC}"
    ls -lh /var/log/pfsense*.log
else
    echo -e "${RED}✗ 未找到 pfSense 日誌文件${NC}"
fi

# 測試 3: 檢查日誌接收
echo -e "\n${YELLOW}[測試 3] 檢查最近的日誌條目...${NC}"
if [ -f /var/log/pfsense_*.log ]; then
    LATEST_LOG=$(ls -t /var/log/pfsense_*.log | head -n1)
    RECENT_ENTRIES=$(tail -n 5 "$LATEST_LOG" 2>/dev/null | wc -l)
    if [ "$RECENT_ENTRIES" -gt 0 ]; then
        echo -e "${GREEN}✓ 找到最近的日誌條目${NC}"
        echo "最後 3 條日誌:"
        tail -n 3 "$LATEST_LOG"
    else
        echo -e "${YELLOW}⚠ 日誌文件存在但無新條目（可能需要從 pfSense 發送測試日誌）${NC}"
    fi
else
    echo -e "${RED}✗ 日誌文件不存在${NC}"
fi

# 測試 4: 檢查 Wazuh Agent 配置
echo -e "\n${YELLOW}[測試 4] 檢查 Wazuh Agent 配置...${NC}"
if grep -q "pfsense" /var/ossec/etc/ossec.conf; then
    echo -e "${GREEN}✓ Wazuh Agent 已配置 pfSense${NC}"
else
    echo -e "${RED}✗ Wazuh Agent 未配置 pfSense${NC}"
fi

# 測試 5: 檢查 Wazuh Agent 狀態
echo -e "\n${YELLOW}[測試 5] 檢查 Wazuh Agent 狀態...${NC}"
if systemctl is-active --quiet wazuh-agent; then
    echo -e "${GREEN}✓ Wazuh Agent 運行中${NC}"
    
    # 檢查 Agent 日誌
    if [ -f /var/ossec/logs/ossec.log ]; then
        ERRORS=$(grep -i "error\|failed" /var/ossec/logs/ossec.log | tail -n 5)
        if [ -z "$ERRORS" ]; then
            echo -e "${GREEN}✓ 無明顯錯誤${NC}"
        else
            echo -e "${YELLOW}⚠ 發現可能的錯誤:${NC}"
            echo "$ERRORS"
        fi
    fi
else
    echo -e "${RED}✗ Wazuh Agent 未運行${NC}"
fi

# 測試 6: 檢查 UDP/TCP 端口監聽
echo -e "\n${YELLOW}[測試 6] 檢查 syslog 端口監聽...${NC}"
if netstat -uln | grep -q ":514 "; then
    echo -e "${GREEN}✓ UDP 514 端口正在監聽${NC}"
else
    echo -e "${RED}✗ UDP 514 端口未監聽${NC}"
fi

if netstat -tln | grep -q ":514 "; then
    echo -e "${GREEN}✓ TCP 514 端口正在監聽${NC}"
else
    echo -e "${YELLOW}⚠ TCP 514 端口未監聽（可選）${NC}"
fi

echo ""
echo "========================================="
echo "測試完成"
echo "========================================="
echo ""
echo "如果所有測試通過，整合應該正常運作。"
echo "如果遇到問題，請檢查："
echo "1. pfSense 遠端日誌配置"
echo "2. 網路連接和防火牆規則"
echo "3. rsyslog 配置"
echo "4. Wazuh Agent 配置和日誌"

