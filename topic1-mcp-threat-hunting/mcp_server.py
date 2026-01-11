#!/usr/bin/env python3
"""
MCP Server for Wazuh - Threat Hunting
透過 MCP (Model Context Protocol) 提供對話式 Threat Hunting 功能
"""

import asyncio
import json
import logging
import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import aiohttp
import yaml
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.server import Server

# 載入環境變數
load_dotenv()

# 配置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 載入配置
CONFIG_FILE = os.getenv('CONFIG_FILE', 'config.yaml')
with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)


class WazuhAPIClient:
    """Wazuh API 客戶端"""
    
    def __init__(self, api_url: str, api_user: str, api_password: str, verify_ssl: bool = False):
        self.api_url = api_url.rstrip('/')
        self.api_user = api_user
        self.api_password = api_password
        self.verify_ssl = verify_ssl
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            connector=aiohttp.TCPConnector(ssl=self.verify_ssl),
            auth=aiohttp.BasicAuth(self.api_user, self.api_password)
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_security_events(self, time_range: int = 3600, limit: int = 100) -> List[Dict]:
        """獲取安全事件"""
        try:
            end_time = datetime.now()
            start_time = end_time - timedelta(seconds=time_range)
            
            url = f"{self.api_url}/events"
            params = {
                'date_from': start_time.isoformat(),
                'date_to': end_time.isoformat(),
                'limit': limit
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('data', {}).get('items', [])
                else:
                    logger.error(f"API 請求失敗: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"獲取安全事件時發生錯誤: {str(e)}")
            return []
    
    async def search_events(self, query: str, time_range: int = 3600) -> List[Dict]:
        """搜尋安全事件"""
        try:
            end_time = datetime.now()
            start_time = end_time - timedelta(seconds=time_range)
            
            url = f"{self.api_url}/events/search"
            params = {
                'q': query,
                'date_from': start_time.isoformat(),
                'date_to': end_time.isoformat()
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('data', {}).get('items', [])
                else:
                    logger.error(f"搜尋請求失敗: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"搜尋事件時發生錯誤: {str(e)}")
            return []
    
    async def get_agents(self) -> List[Dict]:
        """獲取所有 agents"""
        try:
            url = f"{self.api_url}/agents"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('data', {}).get('items', [])
                else:
                    logger.error(f"獲取 agents 失敗: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"獲取 agents 時發生錯誤: {str(e)}")
            return []
    
    async def get_statistics(self) -> Dict[str, Any]:
        """獲取統計資訊"""
        try:
            url = f"{self.api_url}/statistics"
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.error(f"獲取統計資訊失敗: {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"獲取統計資訊時發生錯誤: {str(e)}")
            return {}


class ThreatHuntingAgent:
    """Threat Hunting Agent - 處理查詢並提供智能分析"""
    
    def __init__(self, wazuh_client: WazuhAPIClient):
        self.wazuh_client = wazuh_client
    
    async def analyze_threats(self, query: str) -> Dict[str, Any]:
        """分析威脅查詢"""
        query_lower = query.lower()
        
        # 簡單的關鍵詞匹配（實際應用中可以使用 LLM）
        if 'ssh' in query_lower or '登入' in query_lower:
            return await self._analyze_ssh_threats()
        elif 'nmap' in query_lower or '掃描' in query_lower:
            return await self._analyze_scan_threats()
        elif 'malware' in query_lower or '惡意軟體' in query_lower:
            return await self._analyze_malware_threats()
        elif 'statistics' in query_lower or '統計' in query_lower:
            return await self._get_statistics()
        else:
            # 通用查詢
            events = await self.wazuh_client.search_events(query)
            return {
                'query': query,
                'events': events,
                'count': len(events)
            }
    
    async def _analyze_ssh_threats(self) -> Dict[str, Any]:
        """分析 SSH 相關威脅"""
        events = await self.wazuh_client.search_events('rule.groups:"authentication_success" OR rule.groups:"authentication_failed"')
        return {
            'threat_type': 'SSH',
            'events': events[:50],  # 限制返回數量
            'count': len(events),
            'summary': f"檢測到 {len(events)} 個 SSH 相關事件"
        }
    
    async def _analyze_scan_threats(self) -> Dict[str, Any]:
        """分析掃描相關威脅"""
        events = await self.wazuh_client.search_events('rule.groups:"port_scan" OR rule.groups:"network_scan"')
        return {
            'threat_type': 'Scan',
            'events': events[:50],
            'count': len(events),
            'summary': f"檢測到 {len(events)} 個掃描相關事件"
        }
    
    async def _analyze_malware_threats(self) -> Dict[str, Any]:
        """分析惡意軟體威脅"""
        events = await self.wazuh_client.search_events('rule.level:>=10')
        return {
            'threat_type': 'Malware',
            'events': events[:50],
            'count': len(events),
            'summary': f"檢測到 {len(events)} 個高風險事件"
        }
    
    async def _get_statistics(self) -> Dict[str, Any]:
        """獲取統計資訊"""
        stats = await self.wazuh_client.get_statistics()
        agents = await self.wazuh_client.get_agents()
        return {
            'statistics': stats,
            'agents_count': len(agents),
            'agents': [{'id': a.get('id'), 'name': a.get('name')} for a in agents[:10]]
        }


class MCPServer:
    """MCP Server 主類別"""
    
    def __init__(self):
        wazuh_config = config['wazuh']
        self.wazuh_client = WazuhAPIClient(
            wazuh_config['api_url'],
            wazuh_config['api_user'],
            wazuh_config['api_password'],
            wazuh_config.get('verify_ssl', False)
        )
        self.agent = ThreatHuntingAgent(self.wazuh_client)
        self.server = Server("wazuh-threat-hunting")
        
    async def handle_query(self, query: str) -> Dict[str, Any]:
        """處理查詢請求"""
        async with self.wazuh_client:
            result = await self.agent.analyze_threats(query)
            return result
    
    async def run(self):
        """運行 MCP Server"""
        logger.info("啟動 MCP Server for Wazuh...")
        
        # 這裡應該實現 MCP Server 的實際運行邏輯
        # 由於 MCP 協議的具體實現可能因版本而異，這裡提供一個基本框架
        logger.info("MCP Server 已啟動，等待連接...")


async def main():
    """主函數"""
    server = MCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

