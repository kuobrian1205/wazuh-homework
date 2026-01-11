# 主題 2: pfSense 與 Wazuh 整合設置指南

## 概述

本指南說明如何將 pfSense 防火牆（包括 Sensei 插件）的日誌整合到 Wazuh，實現威脅偵測關聯分析與自動回應。

## 系統架構

```
pfSense (Firewall + Sensei)
    ↓ (syslog)
Wazuh Agent (接收日誌)
    ↓
Wazuh Server (分析與關聯)
    ↓
Active Response (自動阻擋)
```

## 前置需求

1. **pfSense 防火牆**
   - 已安裝並運行
   - 管理員訪問權限
   - 可選：Sensei 插件

2. **Wazuh Agent**
   - 已安裝在與 pfSense 網路相連的系統上
   - 可以接收 UDP/TCP 514 端口

3. **Wazuh Server**
   - 已安裝並運行
   - 可以接收來自 Agent 的資料

## 設置步驟

### 步驟 1: 在 pfSense 上配置遠端日誌

#### 方法 A: 通過 Web 介面

1. 登入 pfSense Web 介面
2. 導航至 `System` > `Advanced` > `System Logs`
3. 找到 `Remote Logging Options` 部分
4. 啟用以下選項：
   - ✅ Enable Remote Logging
   - Remote Syslog Server: `輸入 Wazuh Agent IP 地址`
   - Remote Syslog Contents: 選擇 `Everything` 或自訂
5. 點擊 `Save`

#### 方法 B: 通過 SSH（進階）

```bash
# SSH 到 pfSense
ssh admin@pfsense-ip

# 編輯配置文件
vi /etc/rc.conf.local

# 添加以下行（替換 WAZUH_AGENT_IP）
syslogd_flags="-a WAZUH_AGENT_IP:*"

# 重啟 syslogd
/etc/rc.d/syslogd restart
```

### 步驟 2: 在 Wazuh Agent 上設置 syslog 接收

#### 自動設置（使用腳本）

```bash
cd topic2-pfsense-integration
chmod +x setup_wazuh_agent.sh
sudo ./setup_wazuh_agent.sh
```

#### 手動設置

1. **安裝 rsyslog（如果尚未安裝）**

```bash
sudo apt-get update
sudo apt-get install rsyslog
```

2. **配置 rsyslog**

創建配置文件 `/etc/rsyslog.d/50-pfsense.conf`:

```bash
sudo nano /etc/rsyslog.d/50-pfsense.conf
```

添加以下內容（替換 pfSense IP）：

```
$ModLoad imudp
$UDPServerRun 514
$ModLoad imtcp
$InputTCPServerRun 514

$template pfsense_log, "/var/log/pfsense_%fromhost-ip%.log"

:fromhost-ip, isequal, "PFSENSE_IP" -?pfsense_log
& stop
```

3. **重啟 rsyslog**

```bash
sudo systemctl restart rsyslog
sudo systemctl enable rsyslog
```

4. **驗證監聽**

```bash
sudo netstat -uln | grep 514
```

### 步驟 3: 配置 Wazuh Agent

1. **編輯 Wazuh Agent 配置**

```bash
sudo nano /var/ossec/etc/ossec.conf
```

2. **添加 pfSense 日誌監控配置**

在 `<ossec_config>` 區塊中添加：

```xml
<!-- pfSense Integration -->
<localfile>
  <log_format>syslog</log_format>
  <location>/var/log/pfsense_PFSENSE_IP.log</location>
  <alias>pfsense_firewall</alias>
</localfile>
```

3. **重啟 Wazuh Agent**

```bash
sudo systemctl restart wazuh-agent
sudo systemctl status wazuh-agent
```

### 步驟 4: 在 Wazuh Server 上添加規則

1. **複製規則文件**

```bash
sudo cp wazuh_pfsense_rules.xml /var/ossec/ruleset/rules/pfsense_rules.xml
```

2. **編輯 Wazuh Manager 配置**

```bash
sudo nano /var/ossec/etc/ossec.conf
```

3. **在 `<ruleset>` 區塊中添加**

```xml
<rule>
  <location>rules/pfsense_rules.xml</location>
</rule>
```

4. **重啟 Wazuh Manager**

```bash
sudo systemctl restart wazuh-manager
```

### 步驟 5: 配置 Active Response（可選）

Active Response 可以在偵測到威脅時自動在 pfSense 上阻擋 IP。

1. **複製 Active Response 腳本**

```bash
sudo cp active_response_block_ip.sh /var/ossec/active-response/bin/block-pfsense-ip.sh
sudo chmod 750 /var/ossec/active-response/bin/block-pfsense-ip.sh
sudo chown root:wazuh /var/ossec/active-response/bin/block-pfsense-ip.sh
```

2. **編輯腳本配置**

編輯腳本，設置 pfSense 連接資訊：
- `PFSENSE_HOST`: pfSense IP
- `PFSENSE_USER`: SSH 用戶名
- `PFSENSE_SSH_KEY`: SSH 私鑰路徑

3. **配置 Active Response**

編輯 `/var/ossec/etc/ossec.conf`，添加：

```xml
<command>
  <name>block-pfsense-ip</name>
  <executable>block-pfsense-ip.sh</executable>
  <timeout_allowed>yes</timeout_allowed>
</command>

<active-response>
  <command>block-pfsense-ip</command>
  <location>local</location>
  <rules_id>100201,100202</rules_id>
  <timeout>3600</timeout>
</active-response>
```

## 測試整合

### 運行測試腳本

```bash
chmod +x test_integration.sh
sudo ./test_integration.sh
```

### 手動測試

1. **從 pfSense 發送測試日誌**

在 pfSense 上觸發一些防火牆活動，或使用 logger 命令：

```bash
# 在 Wazuh Agent 上測試接收
logger -n PFSENSE_IP -P 514 "test message from pfSense"
```

2. **檢查日誌接收**

```bash
# 檢查 rsyslog 日誌
sudo tail -f /var/log/pfsense_*.log

# 檢查 Wazuh Agent 日誌
sudo tail -f /var/ossec/logs/ossec.log
```

3. **在 Wazuh Dashboard 查看事件**

登入 Wazuh Dashboard，搜尋 `rule.groups:"pfsense"` 查看 pfSense 相關事件。

## 故障排除

### 問題 1: 無法接收 pfSense 日誌

**檢查項目:**
- pfSense 遠端日誌是否啟用
- Wazuh Agent IP 是否正確
- 網路連接是否正常
- 防火牆是否允許 UDP/TCP 514
- rsyslog 是否運行

**解決方法:**
```bash
# 檢查 rsyslog 狀態
sudo systemctl status rsyslog

# 檢查端口監聽
sudo netstat -uln | grep 514

# 檢查日誌
sudo journalctl -u rsyslog -f
```

### 問題 2: Wazuh Agent 無法讀取日誌文件

**檢查項目:**
- 日誌文件路徑是否正確
- 文件權限是否正確
- Wazuh Agent 用戶是否有讀取權限

**解決方法:**
```bash
# 檢查文件權限
ls -la /var/log/pfsense*.log

# 設置正確權限
sudo chmod 644 /var/log/pfsense*.log
sudo chown root:root /var/log/pfsense*.log
```

### 問題 3: 規則未觸發

**檢查項目:**
- 規則文件是否正確安裝
- Wazuh Manager 配置是否正確
- 日誌格式是否匹配

**解決方法:**
```bash
# 檢查規則文件
sudo ls -la /var/ossec/ruleset/rules/pfsense_rules.xml

# 驗證配置
sudo /var/ossec/bin/verify-keys

# 檢查 Manager 日誌
sudo tail -f /var/ossec/logs/ossec.log
```

### 問題 4: Active Response 不工作

**檢查項目:**
- 腳本權限是否正確
- SSH 連接是否正常
- pfSense 命令是否可用

**解決方法:**
```bash
# 測試 SSH 連接
ssh -i /path/to/key user@pfsense-ip

# 檢查腳本權限
ls -la /var/ossec/active-response/bin/block-pfsense-ip.sh

# 手動測試腳本
sudo /var/ossec/active-response/bin/block-pfsense-ip.sh add root 192.168.1.100 100201
```

## 安全注意事項

1. **SSH 金鑰保護**
   - 使用 SSH 金鑰而非密碼
   - 限制 SSH 金鑰權限
   - 定期輪換金鑰

2. **網路安全**
   - 使用私有網路連接
   - 限制 syslog 來源 IP
   - 考慮使用 VPN

3. **日誌保護**
   - 保護日誌文件權限
   - 定期備份日誌
   - 監控日誌大小

## 進階配置

### Sensei 整合

如果使用 Sensei 插件，可以單獨配置 Sensei 日誌：

```xml
<localfile>
  <log_format>syslog</log_format>
  <location>/var/log/pfsense_sensei.log</location>
  <alias>pfsense_sensei</alias>
</localfile>
```

### 日誌輪轉

配置日誌輪轉以避免磁碟空間耗盡：

創建 `/etc/logrotate.d/pfsense`:

```
/var/log/pfsense*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0644 root root
}
```

## 參考資源

- [pfSense 文檔](https://docs.netgate.com/pfsense/)
- [Sensei 文檔](https://help.untangle.com/hc/en-us/articles/360012639653)
- [Wazuh 文檔](https://documentation.wazuh.com/)
- [rsyslog 文檔](https://www.rsyslog.com/doc/)

