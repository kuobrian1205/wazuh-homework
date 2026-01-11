#!/usr/bin/env python3
"""
測試腳本 - 測試 MCP Server for Wazuh 的功能
"""

import asyncio
import sys
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

# 添加當前目錄到路徑
sys.path.insert(0, '.')

from mcp_server import WazuhAPIClient, ThreatHuntingAgent, MCPServer


class TestWazuhAPIClient(unittest.IsolatedAsyncioTestCase):
    """測試 WazuhAPIClient"""
    
    async def test_client_initialization(self):
        """測試客戶端初始化"""
        client = WazuhAPIClient(
            api_url="https://localhost:55000",
            api_user="test",
            api_password="test"
        )
        self.assertIsNotNone(client)
        self.assertEqual(client.api_url, "https://localhost:55000")


class TestThreatHuntingAgent(unittest.IsolatedAsyncioTestCase):
    """測試 ThreatHuntingAgent"""
    
    async def asyncSetUp(self):
        """設置測試環境"""
        self.mock_client = AsyncMock(spec=WazuhAPIClient)
        self.agent = ThreatHuntingAgent(self.mock_client)
    
    async def test_analyze_ssh_threats(self):
        """測試 SSH 威脅分析"""
        # 模擬 API 響應
        mock_events = [
            {
                'rule': {'id': '5503', 'description': 'SSH authentication failed'},
                'timestamp': '2024-01-11T10:00:00Z',
                'agent': {'name': 'test-agent'}
            }
        ]
        self.mock_client.search_events.return_value = mock_events
        
        result = await self.agent._analyze_ssh_threats()
        
        self.assertIn('threat_type', result)
        self.assertEqual(result['threat_type'], 'SSH')
        self.assertIn('events', result)
        self.assertIn('count', result)
    
    async def test_analyze_scan_threats(self):
        """測試掃描威脅分析"""
        mock_events = [
            {
                'rule': {'id': '100001', 'description': 'Port scan detected'},
                'timestamp': '2024-01-11T10:00:00Z'
            }
        ]
        self.mock_client.search_events.return_value = mock_events
        
        result = await self.agent._analyze_scan_threats()
        
        self.assertEqual(result['threat_type'], 'Scan')
        self.assertGreaterEqual(result['count'], 0)
    
    async def test_get_statistics(self):
        """測試獲取統計資訊"""
        mock_stats = {'total_events': 1000}
        mock_agents = [
            {'id': '001', 'name': 'agent1'},
            {'id': '002', 'name': 'agent2'}
        ]
        
        self.mock_client.get_statistics.return_value = mock_stats
        self.mock_client.get_agents.return_value = mock_agents
        
        result = await self.agent._get_statistics()
        
        self.assertIn('statistics', result)
        self.assertIn('agents_count', result)
        self.assertEqual(result['agents_count'], 2)


class TestMCPServer(unittest.IsolatedAsyncioTestCase):
    """測試 MCPServer"""
    
    @patch('mcp_server.WazuhAPIClient')
    async def test_server_initialization(self, mock_client_class):
        """測試伺服器初始化"""
        server = MCPServer()
        self.assertIsNotNone(server)
        self.assertIsNotNone(server.wazuh_client)
        self.assertIsNotNone(server.agent)


def run_integration_test():
    """運行整合測試（需要實際的 Wazuh 環境）"""
    print("="*60)
    print("整合測試 - 需要實際的 Wazuh 環境")
    print("="*60)
    print("\n此測試需要：")
    print("1. 運行的 Wazuh Server")
    print("2. 有效的 API 憑證")
    print("3. 配置文件正確設置")
    print("\n要運行整合測試，請確保：")
    print("- .env 文件已配置")
    print("- config.yaml 已配置")
    print("- Wazuh API 可訪問")
    
    response = input("\n是否繼續？(y/n): ").strip().lower()
    if response != 'y':
        print("跳過整合測試")
        return
    
    async def test_integration():
        """整合測試"""
        try:
            server = MCPServer()
            
            # 測試基本查詢
            print("\n測試查詢: '顯示統計資訊'")
            result = await server.handle_query("顯示統計資訊")
            print(f"結果: {result}")
            
            print("\n整合測試完成！")
        except Exception as e:
            print(f"\n整合測試失敗: {str(e)}")
            print("請檢查 Wazuh 連接和配置")
    
    asyncio.run(test_integration())


if __name__ == "__main__":
    # 運行單元測試
    print("="*60)
    print("運行單元測試")
    print("="*60)
    unittest.main(verbosity=2, exit=False)
    
    # 詢問是否運行整合測試
    print("\n" + "="*60)
    run_integration_test()

