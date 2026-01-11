#!/bin/bash
# pfSense 設置腳本 - 配置遠端日誌記錄到 Wazuh Agent

set -e

echo "========================================="
echo "pfSense 遠端日誌設置腳本"
echo "========================================="

WAZUH_AGENT_IP=""
PFSENSE_IP="192.168.1.1"

# 顏色輸出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# 獲取 Wazuh Agent IP
if [ -z "$WAZUH_AGENT_IP" ]; then
    read -p "請輸入 Wazuh Agent 的 IP 地址: " WAZUH_AGENT_IP
fi

echo -e "${YELLOW}設置說明:${NC}"
echo "1. 在 pfSense Web 介面中進行以下設置"
echo "2. 導航至: System > Advanced > System Logs"
echo "3. 找到 'Remote Logging Options' 部分"
echo "4. 啟用 'Enable Remote Logging'"
echo "5. 設置 Remote Syslog Server: $WAZUH_AGENT_IP"
echo "6. Remote Syslog Contents: 選擇 'Everything' 或自訂"
echo ""
echo -e "${YELLOW}如果需要通過 SSH 配置（需要 SSH 訪問權限）:${NC}"
echo ""
read -p "您是否有 pfSense SSH 訪問權限？(y/n): " HAS_SSH

if [ "$HAS_SSH" = "y" ]; then
    read -p "pfSense IP 地址 (預設: $PFSENSE_IP): " PFSENSE_IP
    PFSENSE_IP=${PFSENSE_IP:-$PFSENSE_IP}
    
    echo -e "${YELLOW}通過 SSH 配置...${NC}"
    echo "請手動 SSH 到 pfSense 並執行以下命令:"
    echo ""
    echo "ssh admin@$PFSENSE_IP"
    echo ""
    echo "然後編輯 /etc/rc.conf.local 添加:"
    echo "syslogd_flags=\"-a $WAZUH_AGENT_IP:*\""
    echo ""
    echo "重啟 syslogd:"
    echo "service syslogd restart"
fi

echo ""
echo -e "${GREEN}設置完成！${NC}"
echo ""
echo "下一步："
echo "1. 在 Wazuh Agent 上配置 syslog 接收"
echo "2. 複製 wazuh_agent_config.xml 配置到 Wazuh Agent"
echo "3. 複製 wazuh_pfsense_rules.xml 到 Wazuh Server"
echo "4. 重啟 Wazuh Agent 和 Manager"

