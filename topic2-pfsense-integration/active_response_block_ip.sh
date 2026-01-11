#!/bin/bash
# Wazuh Active Response Script - 在 pfSense 上阻擋 IP
# 當偵測到威脅時，自動在 pfSense 防火牆上阻擋 IP

# Wazuh 傳遞的參數
ACTION=$1
USER=$2
IP=$3
RULE_ID=$4

# pfSense 配置
PFSENSE_HOST="192.168.1.1"  # pfSense IP
PFSENSE_USER="admin"
PFSENSE_API_KEY=""  # 需要設置 API Key（如果使用 API）
PFSENSE_SSH_KEY="/path/to/ssh/key"  # SSH 私鑰路徑

# 日誌文件
LOG_FILE="/var/ossec/logs/active-responses.log"

# 日誌函數
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# 通過 SSH 在 pfSense 上添加防火牆規則
block_ip_ssh() {
    local ip=$1
    
    log_message "嘗試阻擋 IP: $ip 通過 SSH"
    
    # 通過 SSH 執行 pfSense 命令添加防火牆規則
    ssh -i "$PFSENSE_SSH_KEY" "$PFSENSE_USER@$PFSENSE_HOST" <<EOF
# 添加防火牆規則阻擋 IP
pfctl -t blocked_ips -T add $ip
pfctl -f /etc/pf.conf
EOF
    
    if [ $? -eq 0 ]; then
        log_message "成功阻擋 IP: $ip"
        return 0
    else
        log_message "阻擋 IP 失敗: $ip"
        return 1
    fi
}

# 通過 pfSense API 阻擋 IP（需要 pfSense API 插件）
block_ip_api() {
    local ip=$1
    
    log_message "嘗試阻擋 IP: $ip 通過 API"
    
    # 使用 curl 調用 pfSense API（範例，需要根據實際 API 調整）
    curl -k -X POST "https://${PFSENSE_HOST}/api/v1/firewall/alias" \
        -H "Authorization: Bearer ${PFSENSE_API_KEY}" \
        -d "name=wazuh_blocked&address=${ip}&type=host"
    
    if [ $? -eq 0 ]; then
        log_message "成功阻擋 IP: $ip"
        return 0
    else
        log_message "阻擋 IP 失敗: $ip"
        return 1
    fi
}

# 移除阻擋（unblock）
unblock_ip_ssh() {
    local ip=$1
    
    log_message "嘗試解除阻擋 IP: $ip"
    
    ssh -i "$PFSENSE_SSH_KEY" "$PFSENSE_USER@$PFSENSE_HOST" <<EOF
pfctl -t blocked_ips -T delete $ip
pfctl -f /etc/pf.conf
EOF
    
    if [ $? -eq 0 ]; then
        log_message "成功解除阻擋 IP: $ip"
        return 0
    else
        log_message "解除阻擋失敗: $ip"
        return 1
    fi
}

# 主邏輯
case "$ACTION" in
    add)
        # 添加阻擋
        if [ -n "$IP" ]; then
            # 優先嘗試 API，如果不可用則使用 SSH
            if [ -n "$PFSENSE_API_KEY" ]; then
                block_ip_api "$IP"
            else
                block_ip_ssh "$IP"
            fi
        else
            log_message "錯誤: 未提供 IP 地址"
            exit 1
        fi
        ;;
    delete)
        # 移除阻擋
        if [ -n "$IP" ]; then
            unblock_ip_ssh "$IP"
        else
            log_message "錯誤: 未提供 IP 地址"
            exit 1
        fi
        ;;
    *)
        log_message "錯誤: 未知的操作 $ACTION"
        exit 1
        ;;
esac

exit 0

