import pymysql
import pypinyin
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from config.database import SessionLocal
from models.city_models import create_city_model
import logging

logger = logging.getLogger(__name__)


class CityDBService:
    """城市数据库服务"""

    def __init__(self):
        self.db = SessionLocal()
        self.city_models = {}

    def get_city_model(self, city_name: str):
        """获取城市对应的数据库模型"""
        if city_name not in self.city_models:
            self.city_models[city_name] = create_city_model(city_name)
        return self.city_models[city_name]

    def search_spots(self, city: str, keyword: str, limit: int = 5) -> List[Dict[str, Any]]:
        """搜索城市景点"""
        try:
            model = self.get_city_model(city)

            # 构建模糊查询
            query = self.db.query(model).filter(
                (model.spot_name.like(f'%{keyword}%')) |
                (model.description.like(f'%{keyword}%')) |
                (model.category.like(f'%{keyword}%'))
            ).limit(limit)

            results = query.all()

            return [
                {
                    "spot_name": r.spot_name,
                    "location": r.location,
                    "district": r.district,
                    "opening_hours": r.opening_hours,
                    "ticket_price": float(r.ticket_price) if r.ticket_price else 0,
                    "ticket_note": r.ticket_note,
                    "category": r.category,
                    "traffic": r.traffic,
                    "description": r.description[:200] + "..." if len(r.description) > 200 else r.description
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"搜索景点失败: {e}")
            return []

    def get_spot_detail(self, city: str, spot_name: str) -> Optional[Dict[str, Any]]:
        """获取景点详情"""
        try:
            model = self.get_city_model(city)
            result = self.db.query(model).filter(model.spot_name == spot_name).first()

            if result:
                return {
                    "spot_name": result.spot_name,
                    "location": result.location,
                    "district": result.district,
                    "opening_hours": result.opening_hours,
                    "ticket_price": float(result.ticket_price) if result.ticket_price else 0,
                    "ticket_note": result.ticket_note,
                    "category": result.category,
                    "traffic": result.traffic,
                    "description": result.description
                }
            return None
        except Exception as e:
            logger.error(f"获取景点详情失败: {e}")
            return None

    def get_spots_by_district(self, city: str, district: str) -> List[Dict[str, Any]]:
        """按行政区查询景点"""
        try:
            model = self.get_city_model(city)
            results = self.db.query(model).filter(model.district == district).all()

            return [
                {
                    "spot_name": r.spot_name,
                    "location": r.location,
                    "category": r.category,
                    "ticket_price": float(r.ticket_price) if r.ticket_price else 0
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"按区域查询失败: {e}")
            return []

    def get_spots_by_category(self, city: str, category: str) -> List[Dict[str, Any]]:
        """按类别查询景点"""
        try:
            model = self.get_city_model(city)
            results = self.db.query(model).filter(model.category.like(f'%{category}%')).all()

            return [
                {
                    "spot_name": r.spot_name,
                    "location": r.location,
                    "district": r.district,
                    "ticket_price": float(r.ticket_price) if r.ticket_price else 0
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"按类别查询失败: {e}")
            return []

    def get_food_recommendations(self, city: str, spot_name: str) -> List[str]:
        """从景点描述中提取美食推荐"""
        try:
            spot = self.get_spot_detail(city, spot_name)
            if spot and spot['description']:
                # 提取"【周边推荐美食】"后面的内容
                import re
                match = re.search(r'【周边推荐美食】(.*?)(?=【|$)', spot['description'])
                if match:
                    foods = match.group(1).strip()
                    return [f.strip() for f in foods.split('、')]
            return []
        except Exception as e:
            logger.error(f"提取美食推荐失败: {e}")
            return []

    def close(self):
        """关闭数据库连接"""
        self.db.close()
# Auto-generated: services/city_db_service.py
