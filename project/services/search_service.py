import aiohttp
import asyncio
import json
from typing import List, Dict, Any, Optional
from urllib.parse import quote
import os
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

# 导入配置
try:
    from config.settings import settings
except ImportError:
    logger.error("无法导入配置模块，请确保config.settings可用")
    raise


class SearchService:
    """搜索引擎服务（支持百度、必应等）"""

    def __init__(self):
        self.baidu_api_key = settings.baidu_api_key.get_secret_value() if settings.baidu_api_key else None
        self.baidu_secret_key = settings.baidu_secret_key.get_secret_value() if settings.baidu_secret_key else None
        self.access_token = None

        if not self.baidu_api_key:
            logger.warning("BAIDU_API_KEY 未配置，实时搜索功能将不可用")

    async def get_baidu_token(self):
        """获取百度API访问令牌"""
        if self.access_token:
            return self.access_token

        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.baidu_api_key,
            "client_secret": self.baidu_secret_key
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                data = await response.json()
                self.access_token = data.get("access_token")
                return self.access_token

    async def baidu_search(self, query: str, num: int = 5) -> List[Dict[str, str]]:
        """百度网页搜索"""
        try:
            token = await self.get_baidu_token()
            if not token:
                return []

            url = "https://aip.baidubce.com/rest/2.0/solution/v1/webSearch"
            params = {
                "access_token": token,
                "query": query,
                "num": num
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = []

                        for item in data.get("result", []):
                            results.append({
                                "title": item.get("title", ""),
                                "snippet": item.get("snippet", ""),
                                "url": item.get("url", ""),
                                "source": "百度搜索"
                            })
                        return results
                    else:
                        logger.error(f"百度搜索失败: {response.status}")
                        return []

        except Exception as e:
            logger.error(f"百度搜索异常: {e}")
            return []

    async def bing_search(self, query: str, num: int = 5) -> List[Dict[str, str]]:
        """必应搜索（备用）"""
        # 这里可以集成必应搜索API
        # 由于需要API密钥，这里返回空列表作为示例
        return []

    async def search(self, query: str, engine: str = "baidu", num: int = 5) -> List[Dict[str, str]]:
        """统一搜索接口"""
        if engine == "baidu":
            return await self.baidu_search(query, num)
        elif engine == "bing":
            return await self.bing_search(query, num)
        else:
            return []

    def format_results(self, results: List[Dict[str, str]]) -> str:
        """格式化搜索结果"""
        if not results:
            return "（没有找到实时相关信息）"

        formatted = "【实时搜索结果】\n"
        for i, result in enumerate(results, 1):
            formatted += f"\n{i}. {result['title']}\n"
            formatted += f"   {result['snippet']}\n"
            formatted += f"   来源：{result['url']}\n"

        return formatted

    async def search_news(self, query: str, days: int = 7) -> List[Dict[str, str]]:
        """搜索近期新闻"""
        # 这里可以实现新闻搜索
        # 可以集成百度新闻API等
        return []

    async def search_weather(self, city: str) -> Dict[str, Any]:
        """搜索天气信息"""
        # 这里可以实现天气查询
        # 建议使用高德地图天气API
        return {}
# Auto-generated: services/search_service.py
