# 主題 1: MCP server for Wazuh - Threat Hunting 展示

## 概述

透過 Wazuh MCP (Model Context Protocol) server 實現對話式的 Threat Hunting 功能，讓使用者能以自然語言的方式查詢和了解資安防護狀況。

## 功能特性

- ✅ 整合 Wazuh API 進行安全事件查詢
- ✅ 對話式 Threat Hunting 介面
- ✅ 智能查詢分析（SSH、掃描、惡意軟體等）
- ✅ 統計資訊查詢
- ✅ Agent 資訊查詢
- ✅ 可選的 LangChain 整合

## 專案結構

```
topic1-mcp-threat-hunting/
├── mcp_server.py          # MCP Server 主程式
├── chat_client.py          # 命令行聊天客戶端
├── test_threat_hunting.py  # 測試腳本
├── config.yaml             # 配置文件
├── requirements.txt        # Python 依賴
├── .env.example           # 環境變數範例
├── setup_guide.md         # 設置指南
└── README.md              # 本文件
```

## 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 配置環境

```bash
# 複製環境變數範例
cp .env.example .env

# 編輯 .env 文件，填入您的 Wazuh API 資訊
nano .env
```

### 3. 配置 YAML

編輯 `config.yaml`，更新 Wazuh API 連接資訊。

### 4. 運行測試客戶端

```bash
python chat_client.py
```

## 使用範例

### 互動式查詢

```bash
$ python chat_client.py

請輸入查詢 (或 'exit' 退出): 顯示最近的 SSH 登入嘗試

正在查詢: 顯示最近的 SSH 登入嘗試...

============================================================
查詢結果
============================================================

摘要: 檢測到 25 個 SSH 相關事件
事件數量: 25

前 5 個事件:

事件 1:
  規則 ID: 5503
  規則名稱: SSHD authentication failed
  等級: 5
  時間: 2024-01-11T10:30:00Z
  Agent: server-01
...
```

### 測試模式

```bash
python chat_client.py --test
```

### 運行測試

```bash
python test_threat_hunting.py
```

## 配置說明

### Wazuh API 配置

在 `config.yaml` 或 `.env` 中配置：

```yaml
wazuh:
  api_url: "https://your-wazuh-server:55000"
  api_user: "wazuh-wui"
  api_password: "your-password"
  verify_ssl: false  # 生產環境建議設為 true
```

### LangChain 整合（可選）

如需使用 LangChain 增強功能：

1. 在 `.env` 中添加 OpenAI API Key
2. 在 `config.yaml` 中啟用 LangChain

## 查詢範例

- "顯示最近的 SSH 登入嘗試"
- "查詢 nmap 掃描事件"
- "顯示高風險威脅"
- "顯示統計資訊"
- "列出所有 agents"

## 測試

### 單元測試

```bash
python test_threat_hunting.py
```

### 整合測試

需要實際的 Wazuh 環境，測試腳本會提示您進行配置。

## 故障排除

請參考 [setup_guide.md](setup_guide.md) 獲取詳細的故障排除指南。

常見問題：
- API 連接失敗 → 檢查 URL、憑證和網路
- 認證失敗 → 驗證用戶名和密碼
- 查詢無結果 → 檢查時間範圍和 Wazuh 數據

## 技術架構

- **MCP Server**: 提供協議層接口
- **WazuhAPIClient**: 處理 Wazuh API 通信
- **ThreatHuntingAgent**: 智能查詢分析
- **Chat Client**: 用戶交互介面

## 進階功能

### 自訂查詢處理

擴展 `ThreatHuntingAgent` 類別以添加自訂查詢邏輯。

### 整合 LangChain

使用 LangChain 實現更智能的自然語言處理。

## 參考資源

- [MCP server for Wazuh](https://github.com/gbrigandi/mcp-server-wazuh)
- [Wazuh API 文檔](https://documentation.wazuh.com/current/user-manual/api/index.html)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [LangChain 文檔](https://python.langchain.com/)

## License

本專案僅供學習和研究使用。
