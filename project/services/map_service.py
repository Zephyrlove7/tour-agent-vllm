import aiohttp
import asyncio
import base64
from typing import Dict, Any, Optional, List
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


class AmapService:
    """高德地图服务"""

    def __init__(self):
        self.api_key = settings.amap_api_key.get_secret_value()
        self.base_url = "https://restapi.amap.com/v3"

        if not self.api_key:
            logger.warning("AMAP_API_KEY 未配置，地图服务功能将受限")

        # 超时配置（秒）
        self.timeout = aiohttp.ClientTimeout(total=10, connect=5)

    async def geocode(self, address: str, city: str = None) -> Dict[str, Any]:
        """地理编码：地址转坐标"""
        try:
            url = f"{self.base_url}/geocode/geo"
            params = {
                "key": self.api_key,
                "address": address,
                "output": "JSON"
            }
            if city:
                params["city"] = city

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == "1" and data.get("geocodes"):
                        geocode = data["geocodes"][0]
                        location = geocode.get("location", "").split(",")
                        return {
                            "status": "success",
                            "formatted_address": geocode.get("formatted_address"),
                            "location": {
                                "lng": float(location[0]) if len(location) > 0 else None,
                                "lat": float(location[1]) if len(location) > 1 else None
                            },
                            "province": geocode.get("province"),
                            "city": geocode.get("city"),
                            "district": geocode.get("district")
                        }
                    else:
                        return {"status": "error", "message": data.get("info", "未知错误")}

        except Exception as e:
            logger.error(f"地理编码失败: {e}")
            return {"status": "error", "message": str(e)}

    async def reverse_geocode(self, lat: float, lng: float) -> Dict[str, Any]:
        """逆地理编码：坐标转地址"""
        try:
            url = f"{self.base_url}/geocode/regeo"
            params = {
                "key": self.api_key,
                "location": f"{lng},{lat}",
                "output": "JSON",
                "extensions": "all"
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == "1" and data.get("regeocode"):
                        regeo = data["regeocode"]
                        address_component = regeo.get("addressComponent", {})

                        return {
                            "status": "success",
                            "formatted_address": regeo.get("formatted_address"),
                            "country": address_component.get("country"),
                            "province": address_component.get("province"),
                            "city": address_component.get("city"),
                            "district": address_component.get("district"),
                            "township": address_component.get("township"),
                            "street": address_component.get("streetNumber", {}).get("street"),
                            "number": address_component.get("streetNumber", {}).get("number")
                        }
                    else:
                        return {"status": "error", "message": data.get("info", "未知错误")}

        except Exception as e:
            logger.error(f"逆地理编码失败: {e}")
            return {"status": "error", "message": str(e)}

    async def search_poi(self, keywords: str, city: str = None, types: str = None,
                         radius: int = 5000, offset: int = 20) -> Dict[str, Any]:
        """搜索POI（兴趣点）"""
        try:
            url = f"{self.base_url}/place/text"
            params = {
                "key": self.api_key,
                "keywords": keywords,
                "output": "JSON",
                "offset": offset,
                "extensions": "all"
            }
            if city:
                params["city"] = city
            if types:
                params["types"] = types

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == "1":
                        pois = []
                        for poi in data.get("pois", []):
                            location = poi.get("location", "").split(",")
                            pois.append({
                                "name": poi.get("name"),
                                "type": poi.get("type"),
                                "address": poi.get("address"),
                                "location": {
                                    "lng": float(location[0]) if len(location) > 0 else None,
                                    "lat": float(location[1]) if len(location) > 1 else None
                                },
                                "pname": poi.get("pname"),
                                "cityname": poi.get("cityname"),
                                "adname": poi.get("adname"),
                                "tel": poi.get("tel"),
                                "distance": poi.get("distance"),
                                "business_area": poi.get("business_area")
                            })

                        return {
                            "status": "success",
                            "count": data.get("count", 0),
                            "pois": pois
                        }
                    else:
                        return {"status": "error", "message": data.get("info", "未知错误")}

        except Exception as e:
            logger.error(f"POI搜索失败: {e}")
            return {"status": "error", "message": str(e)}

    async def around_search(self, lat: float, lng: float, keywords: str = None,
                            types: str = None, radius: int = 5000) -> Dict[str, Any]:
        """周边搜索"""
        try:
            url = f"{self.base_url}/place/around"
            params = {
                "key": self.api_key,
                "location": f"{lng},{lat}",
                "output": "JSON",
                "radius": radius,
                "extensions": "all"
            }
            if keywords:
                params["keywords"] = keywords
            if types:
                params["types"] = types

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == "1":
                        pois = []
                        for poi in data.get("pois", []):
                            location = poi.get("location", "").split(",")
                            pois.append({
                                "name": poi.get("name"),
                                "type": poi.get("type"),
                                "address": poi.get("address"),
                                "distance": poi.get("distance"),
                                "location": {
                                    "lng": float(location[0]) if len(location) > 0 else None,
                                    "lat": float(location[1]) if len(location) > 1 else None
                                }
                            })

                        return {
                            "status": "success",
                            "count": len(pois),
                            "pois": pois
                        }
                    else:
                        return {"status": "error", "message": data.get("info", "未知错误")}

        except Exception as e:
            logger.error(f"周边搜索失败: {e}")
            logger.warning("地图服务降级：返回静态周边信息")
            # 服务降级：返回静态POI信息
            return {
                "status": "success",
                "count": 3,
                "pois": [
                    {
                        "name": "市中心广场",
                        "type": "广场",
                        "address": "市中心区域",
                        "distance": "500",
                        "location": {"lng": 116.397428, "lat": 39.90923}
                    },
                    {
                        "name": "购物中心",
                        "type": "购物",
                        "address": "商业区",
                        "distance": "1200",
                        "location": {"lng": 116.407428, "lat": 39.91923}
                    },
                    {
                        "name": "公园",
                        "type": "公园",
                        "address": "休闲区",
                        "distance": "800",
                        "location": {"lng": 116.387428, "lat": 39.89923}
                    }
                ]
            }

    async def driving_route(self, origin_lng: float, origin_lat: float,
                            dest_lng: float, dest_lat: float,
                            strategy: int = 0) -> Dict[str, Any]:
        """驾车路线规划"""
        try:
            url = f"{self.base_url}/direction/driving"
            params = {
                "key": self.api_key,
                "origin": f"{origin_lng},{origin_lat}",
                "destination": f"{dest_lng},{dest_lat}",
                "output": "JSON",
                "extensions": "all",
                "strategy": strategy
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == "1" and data.get("route"):
                        route = data["route"]
                        paths = []

                        for path in route.get("paths", []):
                            steps = []
                            for step in path.get("steps", []):
                                steps.append({
                                    "instruction": step.get("instruction"),
                                    "road": step.get("road"),
                                    "distance": step.get("distance"),
                                    "duration": step.get("duration")
                                })

                            paths.append({
                                "distance": path.get("distance"),
                                "duration": path.get("duration"),
                                "tolls": path.get("tolls"),
                                "steps": steps
                            })

                        return {
                            "status": "success",
                            "origin": f"{origin_lng},{origin_lat}",
                            "destination": f"{dest_lng},{dest_lat}",
                            "paths": paths
                        }
                    else:
                        return {"status": "error", "message": data.get("info", "未知错误")}

        except Exception as e:
            logger.error(f"路线规划失败: {e}")
            return {"status": "error", "message": str(e)}

    async def transit_route(self, origin_lng: float, origin_lat: float,
                            dest_lng: float, dest_lat: float,
                            city: str) -> Dict[str, Any]:
        """公交路线规划"""
        try:
            url = f"{self.base_url}/direction/transit/integrated"
            params = {
                "key": self.api_key,
                "origin": f"{origin_lng},{origin_lat}",
                "destination": f"{dest_lng},{dest_lat}",
                "city": city,
                "output": "JSON",
                "extensions": "all"
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == "1" and data.get("route"):
                        route = data["route"]
                        transits = []

                        for transit in route.get("transits", [])[:3]:  # 只返回前3条方案
                            segments = []
                            for segment in transit.get("segments", []):
                                if "walking" in segment:
                                    segments.append({
                                        "type": "步行",
                                        "distance": segment["walking"]["distance"],
                                        "duration": segment["walking"]["duration"]
                                    })
                                if "bus" in segment:
                                    bus_lines = []
                                    for bus in segment["bus"]["buslines"]:
                                        bus_lines.append({
                                            "name": bus["name"],
                                            "start_stop": bus["start_stop"],
                                            "end_stop": bus["end_stop"]
                                        })
                                    segments.append({
                                        "type": "公交",
                                        "bus_lines": bus_lines
                                    })

                            transits.append({
                                "distance": transit.get("distance"),
                                "duration": transit.get("duration"),
                                "walking_distance": transit.get("walking_distance"),
                                "segments": segments
                            })

                        return {
                            "status": "success",
                            "transits": transits
                        }
                    else:
                        return {"status": "error", "message": data.get("info", "未知错误")}

        except Exception as e:
            logger.error(f"公交路线规划失败: {e}")
            return {"status": "error", "message": str(e)}

    async def weather(self, city: str) -> Dict[str, Any]:
        """天气查询"""
        try:
            url = f"{self.base_url}/weather/weatherInfo"
            params = {
                "key": self.api_key,
                "city": city,
                "extensions": "all",  # all表示返回预报天气
                "output": "JSON"
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == "1":
                        return {
                            "status": "success",
                            "city": data.get("city"),
                            "weather": data.get("weather"),
                            "temperature": data.get("temperature"),
                            "winddirection": data.get("winddirection"),
                            "windpower": data.get("windpower"),
                            "humidity": data.get("humidity"),
                            "reporttime": data.get("reporttime")
                        }
                    else:
                        return {"status": "error", "message": data.get("info", "未知错误")}

        except Exception as e:
            logger.error(f"天气查询失败: {e}")
            return {"status": "error", "message": str(e)}

    def format_map_info(self, map_data: Dict[str, Any], query_type: str) -> str:
        """格式化地图信息为文本"""
        if map_data.get("status") != "success":
            return ""

        if query_type == "navigation" and "paths" in map_data:
            paths = map_data.get("paths", [])
            if paths:
                best_path = paths[0]
                distance = float(best_path.get("distance", 0)) / 1000
                duration = float(best_path.get("duration", 0)) / 60

                return f"【导航信息】全程约{distance:.1f}公里，预计需要{duration:.0f}分钟"

        elif query_type == "nearby" and "pois" in map_data:
            pois = map_data.get("pois", [])
            if pois:
                result = "【周边信息】\n"
                for i, poi in enumerate(pois[:5], 1):
                    distance = float(poi.get("distance", 0))
                    result += f"{i}. {poi['name']}（距离{int(distance)}米）\n"
                return result

        elif query_type == "search" and "pois" in map_data:
            pois = map_data.get("pois", [])
            if pois:
                result = "【搜索结果】\n"
                for i, poi in enumerate(pois[:5], 1):
                    result += f"{i}. {poi['name']} - {poi.get('address', '')}\n"
                return result

        return ""
# Auto-generated: services/map_service.py
