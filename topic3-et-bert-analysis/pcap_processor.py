#!/usr/bin/env python3
"""
PCAP 處理器 - 從 PCAP 文件提取流量特徵
"""

import logging
import os
from typing import List, Dict, Any, Optional

import numpy as np
import pandas as pd
from scapy.all import rdpcap, IP, TCP, UDP
from scapy.layers.inet import IP, TCP, UDP
from scapy.layers.l2 import Ether

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PCAPProcessor:
    """PCAP 文件處理器"""
    
    def __init__(self, pcap_file: str):
        self.pcap_file = pcap_file
        self.packets = None
        
    def load_pcap(self) -> bool:
        """載入 PCAP 文件"""
        try:
            if not os.path.exists(self.pcap_file):
                logger.error(f"PCAP 文件不存在: {self.pcap_file}")
                return False
            
            logger.info(f"載入 PCAP 文件: {self.pcap_file}")
            self.packets = rdpcap(self.pcap_file)
            logger.info(f"載入了 {len(self.packets)} 個數據包")
            return True
        except Exception as e:
            logger.error(f"載入 PCAP 文件時發生錯誤: {str(e)}")
            return False
    
    def extract_features(self) -> pd.DataFrame:
        """提取流量特徵"""
        if self.packets is None:
            logger.error("請先載入 PCAP 文件")
            return pd.DataFrame()
        
        features = []
        
        for packet in self.packets:
            if packet.haslayer(IP):
                feature = self._extract_packet_features(packet)
                if feature:
                    features.append(feature)
        
        df = pd.DataFrame(features)
        logger.info(f"提取了 {len(df)} 個特徵")
        return df
    
    def _extract_packet_features(self, packet) -> Optional[Dict[str, Any]]:
        """提取單個數據包的特徵"""
        try:
            ip_layer = packet[IP]
            
            feature = {
                'src_ip': ip_layer.src,
                'dst_ip': ip_layer.dst,
                'protocol': ip_layer.proto,
                'packet_length': len(packet),
                'ttl': ip_layer.ttl,
            }
            
            # TCP 特徵
            if packet.haslayer(TCP):
                tcp_layer = packet[TCP]
                feature.update({
                    'src_port': tcp_layer.sport,
                    'dst_port': tcp_layer.dport,
                    'tcp_flags': tcp_layer.flags,
                    'tcp_window': tcp_layer.window,
                })
            
            # UDP 特徵
            elif packet.haslayer(UDP):
                udp_layer = packet[UDP]
                feature.update({
                    'src_port': udp_layer.sport,
                    'dst_port': udp_layer.dport,
                })
            
            # 時間戳
            feature['timestamp'] = float(packet.time)
            
            return feature
            
        except Exception as e:
            logger.warning(f"提取特徵時發生錯誤: {str(e)}")
            return None
    
    def get_session_features(self) -> pd.DataFrame:
        """獲取會話級別的特徵"""
        df = self.extract_features()
        if df.empty:
            return df
        
        # 按 IP 和端口對分組
        sessions = []
        for (src_ip, dst_ip, src_port, dst_port), group in df.groupby(['src_ip', 'dst_ip', 'src_port', 'dst_port']):
            session = {
                'src_ip': src_ip,
                'dst_ip': dst_ip,
                'src_port': src_port,
                'dst_port': dst_port,
                'packet_count': len(group),
                'total_bytes': group['packet_length'].sum(),
                'avg_packet_length': group['packet_length'].mean(),
                'duration': group['timestamp'].max() - group['timestamp'].min(),
            }
            sessions.append(session)
        
        return pd.DataFrame(sessions)


class FeatureExtractor:
    """特徵提取器 - 為 ET-BERT 準備數據"""
    
    @staticmethod
    def extract_flow_features(df: pd.DataFrame) -> np.ndarray:
        """提取流特徵用於 ET-BERT"""
        # 這裡應該實現 ET-BERT 所需的特徵提取邏輯
        # 根據 ET-BERT 論文，需要提取包的序列特徵
        
        # 簡化版本：提取統計特徵
        features = []
        
        if 'packet_length' in df.columns:
            features.extend([
                df['packet_length'].mean(),
                df['packet_length'].std(),
                df['packet_length'].min(),
                df['packet_length'].max(),
            ])
        
        if 'tcp_flags' in df.columns:
            # TCP flags 統計
            pass
        
        return np.array(features)


if __name__ == "__main__":
    # 測試
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python pcap_processor.py <pcap_file>")
        sys.exit(1)
    
    pcap_file = sys.argv[1]
    processor = PCAPProcessor(pcap_file)
    
    if processor.load_pcap():
        df = processor.extract_features()
        print(f"\n提取的特徵:\n{df.head()}")
        print(f"\n特徵統計:\n{df.describe()}")

