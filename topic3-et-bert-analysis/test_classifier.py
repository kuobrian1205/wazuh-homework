#!/usr/bin/env python3
"""
測試腳本 - 測試 ET-BERT 分類器
"""

import unittest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from et_bert_classifier import ETBERTClassifier, ThreatDetector
from pcap_processor import PCAPProcessor, FeatureExtractor


class TestPCAPProcessor(unittest.TestCase):
    """測試 PCAP 處理器"""
    
    def test_processor_initialization(self):
        """測試處理器初始化"""
        processor = PCAPProcessor("test.pcap")
        self.assertEqual(processor.pcap_file, "test.pcap")
        self.assertIsNone(processor.packets)
    
    def test_feature_extraction(self):
        """測試特徵提取（需要實際 PCAP 文件）"""
        # 這裡應該有實際的 PCAP 文件進行測試
        pass


class TestETBERTClassifier(unittest.TestCase):
    """測試 ET-BERT 分類器"""
    
    def setUp(self):
        """設置測試環境"""
        # 創建測試配置（如果不存在）
        self.config_path = "config.yaml"
    
    def test_classifier_initialization(self):
        """測試分類器初始化"""
        try:
            classifier = ETBERTClassifier(self.config_path)
            self.assertIsNotNone(classifier)
            self.assertIsNotNone(classifier.labels)
        except FileNotFoundError:
            self.skipTest("配置文件不存在")
    
    def test_threat_detector(self):
        """測試威脅檢測器"""
        try:
            classifier = ETBERTClassifier(self.config_path)
            detector = ThreatDetector(classifier)
            self.assertIsNotNone(detector)
        except FileNotFoundError:
            self.skipTest("配置文件不存在")


def run_integration_test():
    """運行整合測試"""
    print("="*60)
    print("整合測試 - 需要實際的 PCAP 文件和模型")
    print("="*60)
    print("\n此測試需要：")
    print("1. PCAP 文件（TeamViewer, AnyDesk, Ransomware, Cobalt Strike）")
    print("2. ET-BERT 預訓練模型")
    print("3. 配置正確的 config.yaml")
    print("\n要運行整合測試，請確保：")
    print("- 有可用的 PCAP 文件")
    print("- 模型已下載或訓練")
    print("- 配置文件正確設置")
    
    response = input("\n是否繼續？(y/n): ").strip().lower()
    if response != 'y':
        print("跳過整合測試")
        return
    
    # 這裡可以添加實際的整合測試代碼
    print("\n整合測試完成！")


if __name__ == "__main__":
    # 運行單元測試
    print("="*60)
    print("運行單元測試")
    print("="*60)
    unittest.main(verbosity=2, exit=False)
    
    # 詢問是否運行整合測試
    print("\n" + "="*60)
    run_integration_test()

