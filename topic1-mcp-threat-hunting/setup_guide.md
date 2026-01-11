# 主題 1: MCP Server for Wazuh - Threat Hunting 設置指南

## 概述

本指南將幫助您設置 MCP Server for Wazuh，實現對話式的 Threat Hunting 功能。

## 前置需求

1. **Python 3.8 或更高版本**
   ```bash
   python3 --version
   ```

2. **Wazuh Server**
   - 已安裝並運行的 Wazuh Server
   - API 訪問權限
   - API 憑證（用戶名和密碼）

3. **網路連接**
   - 能夠訪問 Wazuh API 端點

## 安裝步驟

### 步驟 1: 克隆或下載專案

```bash
cd topic1-mcp-threat-hunting
```

### 步驟 2: 創建虛擬環境（推薦）

```bash
# 創建虛擬環境
python3 -m venv venv

# 啟動虛擬環境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 步驟 3: 安裝依賴

```bash
pip install -r requirements.txt
```

### 步驟 4: 配置環境變數

複製環境變數範例文件：

```bash
cp .env.example .env
```

編輯 `.env` 文件，填入您的 Wazuh API 資訊：

```env
WAZUH_API_URL=https://your-wazuh-server:55000
WAZUH_API_USER=wazuh-wui
WAZUH_API_PASSWORD=your-password
```

### 步驟 5: 配置 YAML 文件

編輯 `config.yaml` 文件，更新 Wazuh API 配置：

```yaml
wazuh:
  api_url: "https://your-wazuh-server:55000"
  api_user: "wazuh-wui"
  api_password: "your-password"
  verify_ssl: false  # 生產環境建議設為 true
```

### 步驟 6: 創建日誌目錄

```bash
mkdir -p logs
```

## 使用方式

### 方式 1: 互動式命令行介面

```bash
python chat_client.py
```

這將啟動互動式查詢介面，您可以輸入自然語言查詢，例如：
- "顯示最近的 SSH 登入嘗試"
- "查詢 nmap 掃描事件"
- "顯示高風險威脅"
- "顯示統計資訊"

### 方式 2: 測試模式

```bash
python chat_client.py --test
```

這將執行預設的測試查詢。

### 方式 3: 作為 MCP Server 運行

```bash
python mcp_server.py
```

## 配置說明

### Wazuh API 配置

確保您的 Wazuh Server API 已啟用：

1. 編輯 Wazuh Manager 配置 (`/var/ossec/etc/ossec.conf`):
   ```xml
   <api>
     <hostname>0.0.0.0</hostname>
     <port>55000</port>
     <protocol>https</protocol>
   </api>
   ```

2. 重啟 Wazuh Manager:
   ```bash
   systemctl restart wazuh-manager
   ```

3. 創建 API 用戶（如果尚未創建）:
   ```bash
   /var/ossec/bin/wazuh-authd -t
   ```

### LangChain 整合（可選）

如果您想使用 LangChain 增強功能：

1. 在 `.env` 文件中添加 OpenAI API Key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

2. 在 `config.yaml` 中啟用 LangChain:
   ```yaml
   langchain:
     enabled: true
     model: "gpt-3.5-turbo"
   ```

## 故障排除

### 問題 1: 無法連接到 Wazuh API

**解決方案:**
- 檢查 Wazuh API 是否運行: `systemctl status wazuh-manager`
- 驗證 API URL 和端口是否正確
- 檢查防火牆規則
- 驗證 SSL 證書（如果使用 HTTPS）

### 問題 2: 認證失敗

**解決方案:**
- 確認用戶名和密碼正確
- 檢查 API 用戶是否有足夠的權限
- 驗證 API 用戶是否已正確創建

### 問題 3: 依賴安裝失敗

**解決方案:**
- 確保使用 Python 3.8+
- 升級 pip: `pip install --upgrade pip`
- 使用虛擬環境避免衝突

### 問題 4: 查詢返回空結果

**解決方案:**
- 檢查 Wazuh 是否有事件數據
- 調整查詢時間範圍
- 檢查規則是否正確配置

## 安全注意事項

1. **API 憑證保護**
   - 不要將 `.env` 文件提交到版本控制
   - 使用強密碼
   - 定期輪換 API 憑證

2. **SSL/TLS**
   - 生產環境中啟用 SSL 驗證
   - 使用有效的 SSL 證書

3. **網路安全**
   - 限制 API 訪問 IP
   - 使用 VPN 或私有網路

## 進階配置

### 自訂查詢處理

您可以擴展 `ThreatHuntingAgent` 類別以添加自訂查詢處理邏輯。

### 整合其他 LLM

除了 OpenAI，您也可以整合其他 LLM 提供者，如本地部署的模型。

## 參考資源

- [Wazuh API 文檔](https://documentation.wazuh.com/current/user-manual/api/index.html)
- [MCP 協議文檔](https://modelcontextprotocol.io/)
- [LangChain 文檔](https://python.langchain.com/)

## 下一步

- 探索更多 Threat Hunting 查詢
- 整合到自動化工作流程
- 創建自訂規則和查詢
- 視覺化結果

