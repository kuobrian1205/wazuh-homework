# 主題 3: ET-BERT Encrypted Traffic Analysis

## 概述

使用 ET-BERT (Encrypted Traffic BERT) 進行加密流量分析，針對多種威脅和應用進行檢測，包括 TeamViewer、AnyDesk、Ransomware (PCAP)、Cobalt Strike 等。

## 功能特性

- ✅ PCAP 文件處理和分析
- ✅ ET-BERT 模型整合（預訓練/微調）
- ✅ 加密流量分類
- ✅ 威脅檢測（TeamViewer、AnyDesk、Ransomware、Cobalt Strike）
- ✅ 多 LLM 模型比較
- ✅ 評估指標計算

## 專案結構

```
topic3-et-bert-analysis/
├── pcap_processor.py      # PCAP 處理器
├── et_bert_classifier.py  # ET-BERT 分類器
├── test_classifier.py     # 測試腳本
├── config.yaml            # 配置文件
├── requirements.txt       # Python 依賴
├── setup_guide.md         # 設置指南
└── README.md              # 本文件
```

## 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 配置

編輯 `config.yaml`，設置模型路徑和數據路徑。

### 3. 使用分類器

```bash
python et_bert_classifier.py <pcap_file>
```

### 4. 處理 PCAP 文件

```bash
python pcap_processor.py <pcap_file>
```

## 使用範例

### 基本使用

```python
from et_bert_classifier import ETBERTClassifier, ThreatDetector

# 初始化分類器
classifier = ETBERTClassifier("config.yaml")
classifier.load_model()

# 檢測威脅
detector = ThreatDetector(classifier)
result = detector.analyze_pcap("traffic.pcap")

print(f"檢測到 {result['threat_count']} 個威脅")
```

### PCAP 處理

```python
from pcap_processor import PCAPProcessor

processor = PCAPProcessor("traffic.pcap")
processor.load_pcap()
features_df = processor.extract_features()
print(features_df.head())
```

## 配置說明

### 模型配置

在 `config.yaml` 中配置：

```yaml
model:
  model_path: "models/et-bert-base"
  fine_tuned_path: "models/et-bert-fine-tuned"
  device: "cuda"  # 或 "cpu"
```

### 數據配置

```yaml
data:
  pcap_dir: "data/pcaps"
  targets:
    - "TeamViewer"
    - "AnyDesk"
    - "Ransomware"
    - "CobaltStrike"
```

## 檢測目標

- **TeamViewer**: 檢測 TeamViewer 加密流量
- **AnyDesk**: 檢測 AnyDesk 連接
- **Ransomware**: 從 PCAP 分析勒索軟體通信
- **Cobalt Strike**: 檢測 Cobalt Strike C2 通信

## 測試

運行測試腳本：

```bash
python test_classifier.py
```

## 注意事項

1. **模型下載**: ET-BERT 模型需要下載或訓練
2. **PCAP 文件**: 需要實際的 PCAP 文件進行分析
3. **GPU 支持**: 建議使用 GPU 加速推理
4. **數據標記**: 訓練數據需要正確標記

## 參考資源

- ET-BERT 論文和模型
- [Scapy 文檔](https://scapy.readthedocs.io/)
- [Transformers 庫](https://huggingface.co/docs/transformers/)
- [PyShark 文檔](https://kiminewt.github.io/pyshark/)

## License

本專案僅供學習和研究使用。
