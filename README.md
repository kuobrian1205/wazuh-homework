# Wazuh 資安專案作業

本專案包含三個 Wazuh 相關的資安研究主題，涵蓋 Threat Hunting、防火牆整合和加密流量分析。

## 📋 專案概述

本專案實現了三個主要的資安監控和分析主題：

1. **MCP Server for Wazuh - Threat Hunting** - 對話式威脅搜尋
2. **pfSense 與 Wazuh 整合** - 防火牆日誌整合與自動回應
3. **ET-BERT Encrypted Traffic Analysis** - 加密流量分析與威脅檢測

## 📁 專案結構

```
wazuh-homework/
├── topic1-mcp-threat-hunting/      # 主題1: MCP Threat Hunting
│   ├── mcp_server.py
│   ├── chat_client.py
│   ├── test_threat_hunting.py
│   ├── config.yaml
│   ├── requirements.txt
│   ├── setup_guide.md
│   └── README.md
│
├── topic2-pfsense-integration/     # 主題2: pfSense 整合
│   ├── wazuh_pfsense_rules.xml
│   ├── wazuh_agent_config.xml
│   ├── active_response_block_ip.sh
│   ├── setup_pfsense.sh
│   ├── setup_wazuh_agent.sh
│   ├── test_integration.sh
│   ├── setup_guide.md
│   └── README.md
│
├── topic3-et-bert-analysis/        # 主題3: ET-BERT 分析
│   ├── pcap_processor.py
│   ├── et_bert_classifier.py
│   ├── test_classifier.py
│   ├── config.yaml
│   ├── requirements.txt
│   ├── setup_guide.md
│   └── README.md
│
├── requirements.txt                # 統一依賴文件
├── .gitignore                      # Git 忽略文件
└── README.md                       # 本文件
```

## 🚀 快速開始

### 前置需求

- Python 3.8 或更高版本
- Wazuh Server/Agent（主題 1 和 2）
- pfSense 防火牆（主題 2，可選）
- CUDA GPU（主題 3，可選但推薦）

### 安裝

1. **克隆專案**

```bash
git clone <repository-url>
cd wazuh-homework
```

2. **選擇主題並安裝依賴**

每個主題都有獨立的 `requirements.txt`，請根據需要安裝：

```bash
# 主題 1
cd topic1-mcp-threat-hunting
pip install -r requirements.txt

# 主題 2（主要是配置文件，Python 依賴可選）
cd ../topic2-pfsense-integration

# 主題 3
cd ../topic3-et-bert-analysis
pip install -r requirements.txt
```

## 📚 各主題詳細說明

### 主題 1: MCP Server for Wazuh - Threat Hunting

透過 MCP (Model Context Protocol) 實現對話式的 Threat Hunting 功能。

**主要功能:**
- 整合 Wazuh API 進行安全事件查詢
- 對話式 Threat Hunting 介面
- 智能查詢分析（SSH、掃描、惡意軟體等）
- 可選的 LangChain 整合

**快速開始:**
```bash
cd topic1-mcp-threat-hunting
# 配置 config.yaml 和 .env
python chat_client.py
```

**詳細文檔:** [topic1-mcp-threat-hunting/README.md](topic1-mcp-threat-hunting/README.md)

### 主題 2: pfSense 與 Wazuh/Sensei 整合

將 pfSense 防火牆（包括 Sensei 插件）的日誌整合到 Wazuh 進行威脅偵測與自動回應。

**主要功能:**
- pfSense syslog 日誌收集
- Sensei 威脅資料整合
- Wazuh 規則解析
- Active Response - 自動 IP 阻擋

**快速開始:**
```bash
cd topic2-pfsense-integration
# 在 pfSense 上配置遠端日誌
sudo ./setup_wazuh_agent.sh
# 在 Wazuh Server 上添加規則
```

**詳細文檔:** [topic2-pfsense-integration/README.md](topic2-pfsense-integration/README.md)

### 主題 3: ET-BERT Encrypted Traffic Analysis

使用 ET-BERT 進行加密流量分析，檢測 TeamViewer、AnyDesk、Ransomware、Cobalt Strike 等威脅。

**主要功能:**
- PCAP 文件處理和分析
- ET-BERT 模型整合
- 加密流量分類
- 威脅檢測
- 多 LLM 模型比較

**快速開始:**
```bash
cd topic3-et-bert-analysis
# 配置 config.yaml
python et_bert_classifier.py <pcap_file>
```

**詳細文檔:** [topic3-et-bert-analysis/README.md](topic3-et-bert-analysis/README.md)

## 🧪 測試

每個主題都包含測試腳本：

```bash
# 主題 1
cd topic1-mcp-threat-hunting
python test_threat_hunting.py

# 主題 2
cd ../topic2-pfsense-integration
sudo ./test_integration.sh

# 主題 3
cd ../topic3-et-bert-analysis
python test_classifier.py
```

## 📖 設置指南

每個主題都有詳細的設置指南：

- [主題 1 設置指南](topic1-mcp-threat-hunting/setup_guide.md)
- [主題 2 設置指南](topic2-pfsense-integration/setup_guide.md)
- [主題 3 設置指南](topic3-et-bert-analysis/setup_guide.md)

## 🔧 配置說明

### 主題 1 配置

編輯 `topic1-mcp-threat-hunting/config.yaml` 和 `.env` 文件：

```yaml
wazuh:
  api_url: "https://your-wazuh-server:55000"
  api_user: "wazuh-wui"
  api_password: "your-password"
```

### 主題 2 配置

- 在 pfSense Web 介面配置遠端日誌
- 編輯 Wazuh Agent 和 Server 配置（參考設置指南）

### 主題 3 配置

編輯 `topic3-et-bert-analysis/config.yaml`：

```yaml
model:
  model_path: "models/et-bert-base"
  device: "cuda"  # 或 "cpu"
data:
  pcap_dir: "data/pcaps"
```

## 🐛 故障排除

各主題的故障排除指南請參考各自的設置指南文檔。

**常見問題:**
- 連接失敗 → 檢查網路和配置
- 認證失敗 → 驗證憑證
- 依賴安裝失敗 → 使用虛擬環境
- 模型載入失敗 → 檢查模型路徑

## 📝 開發說明

### 程式碼結構

- **主題 1**: Python 模組，使用 async/await 進行異步處理
- **主題 2**: Shell 腳本和 XML 配置文件
- **主題 3**: Python 模組，使用 PyTorch 和 Transformers

### 貢獻指南

1. Fork 專案
2. 創建功能分支
3. 提交更改
4. 推送到分支
5. 創建 Pull Request

## 📄 License

本專案僅供學習和研究使用。

## 🙏 致謝

- [Wazuh](https://wazuh.com/) - 開源安全監控平台
- [pfSense](https://www.pfsense.org/) - 開源防火牆
- [ET-BERT](https://github.com/) - 加密流量分析模型
- [MCP](https://modelcontextprotocol.io/) - Model Context Protocol

## 📧 聯絡

如有問題或建議，請創建 Issue 或 Pull Request。

---

**注意**: 本專案為學習和研究用途，請勿用於生產環境或未經授權的測試。
