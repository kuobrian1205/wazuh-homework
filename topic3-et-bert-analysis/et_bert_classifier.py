#!/usr/bin/env python3
"""
ET-BERT 分類器 - 使用 ET-BERT 進行加密流量分類
"""

import logging
import os
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import yaml

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ETBERTClassifier:
    """ET-BERT 分類器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.model = None
        self.tokenizer = None
        self.device = torch.device(self.config['model']['device'] if torch.cuda.is_available() else "cpu")
        self.labels = self.config['data']['targets']
        self.label_to_id = {label: idx for idx, label in enumerate(self.labels)}
        self.id_to_label = {idx: label for label, idx in self.label_to_id.items()}
        
    def load_model(self, model_path: Optional[str] = None):
        """載入預訓練或微調模型"""
        if model_path is None:
            model_path = self.config['model'].get('fine_tuned_path') or self.config['model']['model_path']
        
        logger.info(f"載入模型: {model_path}")
        
        try:
            # 注意：這裡使用 BERT 作為範例，實際應該使用 ET-BERT 模型
            # 由於 ET-BERT 可能不可用，這裡提供一個範例框架
            model_name = "bert-base-uncased"  # 替換為 ET-BERT 模型
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                model_name,
                num_labels=len(self.labels)
            )
            self.model.to(self.device)
            self.model.eval()
            
            logger.info("模型載入成功")
        except Exception as e:
            logger.error(f"載入模型失敗: {str(e)}")
            raise
    
    def preprocess_features(self, features: np.ndarray) -> torch.Tensor:
        """預處理特徵為模型輸入格式"""
        # ET-BERT 需要將流量特徵轉換為序列格式
        # 這裡提供一個簡化的範例
        
        # 將特徵轉換為字符串序列（實際實現應該更複雜）
        sequences = [str(f.tolist()) for f in features]
        
        # Tokenize
        encoded = self.tokenizer(
            sequences,
            padding=True,
            truncation=True,
            max_length=self.config['model']['max_length'],
            return_tensors="pt"
        )
        
        return encoded.to(self.device)
    
    def predict(self, features: np.ndarray) -> List[Dict[str, Any]]:
        """預測流量類型"""
        if self.model is None:
            raise ValueError("模型未載入，請先調用 load_model()")
        
        # 預處理
        inputs = self.preprocess_features(features)
        
        # 預測
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            probabilities = torch.softmax(logits, dim=-1)
            predictions = torch.argmax(logits, dim=-1)
        
        # 轉換為結果
        results = []
        for idx, pred_id in enumerate(predictions.cpu().numpy()):
            result = {
                'prediction': self.id_to_label[pred_id],
                'confidence': float(probabilities[idx][pred_id]),
                'probabilities': {
                    self.id_to_label[i]: float(probabilities[idx][i])
                    for i in range(len(self.labels))
                }
            }
            results.append(result)
        
        return results
    
    def evaluate(self, test_features: np.ndarray, test_labels: List[str]) -> Dict[str, Any]:
        """評估模型性能"""
        predictions = self.predict(test_features)
        pred_labels = [p['prediction'] for p in predictions]
        
        # 計算指標
        accuracy = accuracy_score(test_labels, pred_labels)
        precision, recall, f1, _ = precision_recall_fscore_support(
            test_labels, pred_labels, average='weighted', zero_division=0
        )
        cm = confusion_matrix(test_labels, pred_labels, labels=self.labels)
        
        results = {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'confusion_matrix': cm.tolist(),
            'labels': self.labels
        }
        
        return results


class ThreatDetector:
    """威脅檢測器 - 使用 ET-BERT 檢測特定威脅"""
    
    def __init__(self, classifier: ETBERTClassifier):
        self.classifier = classifier
        self.threat_labels = ["TeamViewer", "AnyDesk", "Ransomware", "CobaltStrike"]
    
    def detect_threats(self, features: np.ndarray) -> List[Dict[str, Any]]:
        """檢測威脅"""
        predictions = self.classifier.predict(features)
        
        threats = []
        for idx, pred in enumerate(predictions):
            if pred['prediction'] in self.threat_labels:
                threat = {
                    'index': idx,
                    'threat_type': pred['prediction'],
                    'confidence': pred['confidence'],
                    'details': pred
                }
                threats.append(threat)
        
        return threats
    
    def analyze_pcap(self, pcap_file: str):
        """分析 PCAP 文件"""
        from pcap_processor import PCAPProcessor
        
        processor = PCAPProcessor(pcap_file)
        if not processor.load_pcap():
            return None
        
        df = processor.extract_features()
        if df.empty:
            return None
        
        # 提取特徵（簡化版本）
        features = df[['packet_length', 'src_port', 'dst_port']].values
        
        # 檢測威脅
        threats = self.detect_threats(features)
        
        return {
            'pcap_file': pcap_file,
            'total_packets': len(df),
            'threats': threats,
            'threat_count': len(threats)
        }


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python et_bert_classifier.py <pcap_file>")
        sys.exit(1)
    
    pcap_file = sys.argv[1]
    
    # 初始化分類器
    classifier = ETBERTClassifier()
    classifier.load_model()
    
    # 檢測威脅
    detector = ThreatDetector(classifier)
    result = detector.analyze_pcap(pcap_file)
    
    if result:
        print(f"\n分析結果: {pcap_file}")
        print(f"總數據包數: {result['total_packets']}")
        print(f"檢測到威脅: {result['threat_count']}")
        for threat in result['threats']:
            print(f"  - {threat['threat_type']} (置信度: {threat['confidence']:.2f})")

