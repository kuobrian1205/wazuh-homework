#!/usr/bin/env python3
"""
簡化的 Chat Client - 用於測試 MCP Server
提供命令行介面進行 Threat Hunting 查詢
"""

import asyncio
import json
import sys
from datetime import datetime

from mcp_server import MCPServer, config


def print_results(result: dict):
    """格式化打印結果"""
    print("\n" + "="*60)
    print("查詢結果")
    print("="*60)
    
    if 'summary' in result:
        print(f"\n摘要: {result['summary']}")
    
    if 'count' in result:
        print(f"事件數量: {result['count']}")
    
    if 'events' in result:
        events = result['events']
        if events:
            print(f"\n前 {min(5, len(events))} 個事件:")
            for i, event in enumerate(events[:5], 1):
                print(f"\n事件 {i}:")
                print(f"  規則 ID: {event.get('rule', {}).get('id', 'N/A')}")
                print(f"  規則名稱: {event.get('rule', {}).get('description', 'N/A')}")
                print(f"  等級: {event.get('rule', {}).get('level', 'N/A')}")
                print(f"  時間: {event.get('timestamp', 'N/A')}")
                if 'agent' in event:
                    print(f"  Agent: {event['agent'].get('name', 'N/A')}")
    
    if 'statistics' in result:
        print("\n統計資訊:")
        print(json.dumps(result['statistics'], indent=2, ensure_ascii=False))
    
    if 'agents' in result:
        print(f"\nAgents ({result.get('agents_count', 0)}):")
        for agent in result['agents']:
            print(f"  - {agent.get('name', 'N/A')} (ID: {agent.get('id', 'N/A')})")
    
    print("="*60 + "\n")


async def interactive_mode():
    """互動模式"""
    print("="*60)
    print("Wazuh Threat Hunting - 對話式查詢介面")
    print("="*60)
    print("\n可用的查詢範例:")
    print("  - '顯示最近的 SSH 登入嘗試'")
    print("  - '查詢 nmap 掃描事件'")
    print("  - '顯示高風險威脅'")
    print("  - '顯示統計資訊'")
    print("  - 'exit' 或 'quit' 退出\n")
    
    server = MCPServer()
    
    while True:
        try:
            query = input("\n請輸入查詢 (或 'exit' 退出): ").strip()
            
            if not query:
                continue
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("再見！")
                break
            
            print(f"\n正在查詢: {query}...")
            result = await server.handle_query(query)
            print_results(result)
            
        except KeyboardInterrupt:
            print("\n\n中斷操作。再見！")
            break
        except Exception as e:
            print(f"\n錯誤: {str(e)}")
            import traceback
            traceback.print_exc()


async def test_queries():
    """測試查詢"""
    print("執行測試查詢...\n")
    
    server = MCPServer()
    
    test_queries_list = [
        "顯示最近的 SSH 登入嘗試",
        "查詢 nmap 掃描事件",
        "顯示高風險威脅",
        "顯示統計資訊"
    ]
    
    for query in test_queries_list:
        print(f"\n測試查詢: {query}")
        print("-" * 60)
        try:
            result = await server.handle_query(query)
            print_results(result)
        except Exception as e:
            print(f"錯誤: {str(e)}")
        
        await asyncio.sleep(1)  # 避免請求過快


def main():
    """主函數"""
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        asyncio.run(test_queries())
    else:
        asyncio.run(interactive_mode())


if __name__ == "__main__":
    main()

