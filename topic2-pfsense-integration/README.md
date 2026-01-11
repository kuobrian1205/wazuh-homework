# 主題 2: pfSense 與 Wazuh/Sensei 整合

## 概述

透過 Wazuh Agent 將 pfSense 防火牆的資料（包括 Sensei 插件資料）傳送到 Wazuh Server 進行偵測關聯分析與自動回應（例如：阻擋威脅 IP）。

## 功能特性

- ✅ pfSense syslog 日誌收集
- ✅ Sensei 威脅資料整合
- ✅ Wazuh 規則解析
- ✅ 威脅關聯分析
- ✅ Active Response - 自動 IP 阻擋
- ✅ 自動化設置腳本

## 專案結構

```
topic2-pfsense-integration/
├── wazuh_pfsense_rules.xml      # Wazuh 規則文件
├── wazuh_agent_config.xml        # Wazuh Agent 配置片段
├── active_response_block_ip.sh   # Active Response 腳本
├── rsyslog.conf.example          # rsyslog 配置範例
├── setup_pfsense.sh              # pfSense 設置腳本
├── setup_wazuh_agent.sh          # Wazuh Agent 設置腳本
├── test_integration.sh           # 整合測試腳本
├── setup_guide.md                # 詳細設置指南
├── requirements.txt              # Python 依賴（可選）
└── README.md                     # 本文件
```

## 快速開始

### 1. 在 pfSense 上配置遠端日誌

```bash
# 使用設置腳本（需要手動配置）
chmod +x setup_pfsense.sh
./setup_pfsense.sh
```

或通過 Web 介面：
- `System` > `Advanced` > `System Logs`
- 啟用 `Remote Logging`
- 設置 Wazuh Agent IP

### 2. 在 Wazuh Agent 上設置

```bash
chmod +x setup_wazuh_agent.sh
sudo ./setup_wazuh_agent.sh
```

### 3. 在 Wazuh Server 上添加規則

```bash
sudo cp wazuh_pfsense_rules.xml /var/ossec/ruleset/rules/pfsense_rules.xml
# 編輯 /var/ossec/etc/ossec.conf 添加規則文件引用
sudo systemctl restart wazuh-manager
```

### 4. 測試整合

```bash
chmod +x test_integration.sh
sudo ./test_integration.sh
```

## 詳細設置

請參考 [setup_guide.md](setup_guide.md) 獲取完整的設置指南。

## 配置說明

### Wazuh Agent 配置

添加 pfSense 日誌監控：

```xml
<localfile>
  <log_format>syslog</log_format>
  <location>/var/log/pfsense_IP.log</location>
  <alias>pfsense_firewall</alias>
</localfile>
```

### Wazuh 規則

規則包括：
- 防火牆阻擋事件（等級 5-10）
- Sensei 威脅偵測（等級 10-12）
- Active Response 觸發條件

### Active Response（可選）

配置自動 IP 阻擋：

```xml
<active-response>
  <command>block-pfsense-ip</command>
  <location>local</location>
  <rules_id>100201,100202</rules_id>
</active-response>
```

## 測試

運行測試腳本驗證整合：

```bash
sudo ./test_integration.sh
```

測試項目：
- rsyslog 狀態
- 日誌文件存在
- 日誌接收
- Wazuh Agent 配置
- 端口監聽

## 故障排除

常見問題和解決方法請參考 [setup_guide.md](setup_guide.md#故障排除)。

## 參考資源

- [pfSense 文檔](https://docs.netgate.com/pfsense/)
- [Sensei 文檔](https://help.untangle.com/hc/en-us/articles/360012639653)
- [Wazuh 文檔](https://documentation.wazuh.com/)
- [Wazuh Active Response](https://documentation.wazuh.com/current/user-manual/capabilities/active-response/)
