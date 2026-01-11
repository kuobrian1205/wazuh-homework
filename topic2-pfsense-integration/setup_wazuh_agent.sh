#!/bin/bash
# Wazuh Agent 設置腳本 - 配置接收 pfSense syslog

set -e

echo "========================================="
echo "Wazuh Agent - pfSense 整合設置"
echo "========================================="

# 顏色輸出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# 檢查是否為 root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}請使用 sudo 執行此腳本${NC}"
    exit 1
fi

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo -e "${YELLOW}[1/4] 檢查 rsyslog 安裝...${NC}"
if ! command -v rsyslogd &> /dev/null; then
    echo "安裝 rsyslog..."
    apt-get update
    apt-get install -y rsyslog
else
    echo -e "${GREEN}rsyslog 已安裝${NC}"
fi

echo -e "${YELLOW}[2/4] 配置 rsyslog 接收 pfSense 日誌...${NC}"
# 備份原始配置
cp /etc/rsyslog.conf /etc/rsyslog.conf.backup.$(date +%Y%m%d_%H%M%S)

# 創建 pfSense 專用配置
cat > /etc/rsyslog.d/50-pfsense.conf <<'EOF'
# pfSense syslog 接收配置
$ModLoad imudp
$UDPServerRun 514
$ModLoad imtcp
$InputTCPServerRun 514

# 創建日誌目錄
$template pfsense_log, "/var/log/pfsense_%fromhost-ip%.log"

# 接收 pfSense 日誌（請根據實際 pfSense IP 修改）
:fromhost-ip, isequal, "192.168.1.1" -?pfsense_log
& stop
EOF

echo -e "${YELLOW}請編輯 /etc/rsyslog.d/50-pfsense.conf 並更新 pfSense IP 地址${NC}"
read -p "pfSense IP 地址: " PFSENSE_IP
sed -i "s/192.168.1.1/$PFSENSE_IP/g" /etc/rsyslog.d/50-pfsense.conf

# 創建日誌目錄
mkdir -p /var/log
touch /var/log/pfsense_${PFSENSE_IP}.log
chmod 644 /var/log/pfsense_${PFSENSE_IP}.log

echo -e "${YELLOW}[3/4] 配置 Wazuh Agent...${NC}"
# 備份 Wazuh 配置
cp /var/ossec/etc/ossec.conf /var/ossec/etc/ossec.conf.backup.$(date +%Y%m%d_%H%M%S)

# 檢查是否已有配置
if ! grep -q "pfsense" /var/ossec/etc/ossec.conf; then
    # 在 </ossec_config> 前添加配置
    sed -i '/<\/ossec_config>/i\
  <!-- pfSense Integration -->\
  <localfile>\
    <log_format>syslog</log_format>\
    <location>/var/log/pfsense_'${PFSENSE_IP}'.log</location>\
    <alias>pfsense_firewall</alias>\
  </localfile>\
' /var/ossec/etc/ossec.conf
    
    echo -e "${GREEN}Wazuh Agent 配置已添加${NC}"
else
    echo -e "${YELLOW}pfSense 配置已存在，跳過${NC}"
fi

echo -e "${YELLOW}[4/4] 重啟服務...${NC}"
systemctl restart rsyslog
systemctl restart wazuh-agent

echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}設置完成！${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "下一步："
echo "1. 在 pfSense 上配置遠端日誌記錄到此 Agent"
echo "2. 複製 wazuh_pfsense_rules.xml 到 Wazuh Server"
echo "3. 在 Wazuh Server 的 ossec.conf 中添加規則文件"
echo "4. 測試日誌接收"

