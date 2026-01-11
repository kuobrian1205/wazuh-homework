# 主題 3: ET-BERT Encrypted Traffic Analysis 設置指南

## 概述

本指南說明如何設置和使用 ET-BERT 進行加密流量分析。

## 前置需求

1. **Python 3.8+**
2. **CUDA GPU** (可選，但推薦)
3. **PCAP 文件** (用於測試和訓練)
4. **ET-BERT 模型** (需要下載或訓練)

## 安裝步驟

### 步驟 1: 創建虛擬環境

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 步驟 2: 安裝依賴

```bash
pip install -r requirements.txt
```

### 步驟 3: 下載模型（如果可用）

```bash
# 如果 ET-BERT 模型公開可用，下載並放在 models/ 目錄
mkdir -p models
# 下載模型文件
```

### 步驟 4: 準備數據

```bash
# 創建數據目錄
mkdir -p data/pcaps
mkdir -p data/processed

# 將 PCAP 文件放在 data/pcaps/ 目錄
```

### 步驟 5: 配置

編輯 `config.yaml`，設置：
- 模型路徑
- 數據路徑
- 設備（CPU/GPU）

## 使用方式

### 基本分析

```bash
python et_bert_classifier.py data/pcaps/traffic.pcap
```

### PCAP 處理

```bash
python pcap_processor.py data/pcaps/traffic.pcap
```

### 運行測試

```bash
python test_classifier.py
```

## 模型訓練（可選）

如果需要微調模型，需要準備標記數據並使用訓練腳本。

## 故障排除

### 問題 1: 模型載入失敗

**解決方案:**
- 檢查模型路徑是否正確
- 確認模型文件存在
- 檢查 transformers 庫版本

### 問題 2: PCAP 處理錯誤

**解決方案:**
- 確保已安裝 scapy
- 檢查 PCAP 文件是否損壞
- 驗證文件權限

### 問題 3: GPU 不可用

**解決方案:**
- 在 config.yaml 中設置 `device: "cpu"`
- 檢查 CUDA 是否安裝
- 驗證 PyTorch CUDA 支持

## 參考資源

- ET-BERT 論文
- [Transformers 文檔](https://huggingface.co/docs/transformers/)
- [Scapy 文檔](https://scapy.readthedocs.io/)

