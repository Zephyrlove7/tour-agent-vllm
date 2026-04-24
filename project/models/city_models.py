from sqlalchemy import Column, Integer, String, Float, Text, TIMESTAMP
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class BaseScenicSpot(Base):
    """景点基础模型 - 所有城市共用结构"""
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    spot_name = Column(String(100), nullable=False, unique=True)
    pinyin_name = Column(String(200), default='')
    location = Column(String(200), nullable=False)
    district = Column(String(50), nullable=False)
    opening_hours = Column(String(300), nullable=False)
    ticket_price = Column(Float, default=0.0)
    ticket_note = Column(String(300), default='')
    category = Column(String(50), nullable=False)
    traffic = Column(String(500), default='')
    description = Column(Text)
    created_at = Column(TIMESTAMP, default=datetime.now)
    updated_at = Column(TIMESTAMP, default=datetime.now, onupdate=datetime.now)


# 动态创建各城市的数据表类
def create_city_model(city_name):
    """动态创建城市数据模型"""
    class_name = f"{city_name.capitalize()}ScenicSpot"
    table_name = f"{city_name}_scenic_spots"

    return type(
        class_name,
        (BaseScenicSpot,),
        {'__tablename__': table_name, '__table_args__': {'extend_existing': True}}
    )


# 预创建一些城市模型
BeijingScenicSpot = create_city_model('beijing')
XianScenicSpot = create_city_model('xian')
HangzhouScenicSpot = create_city_model('hangzhou')
ChengduScenicSpot = create_city_model('chengdu')
GuangzhouScenicSpot = create_city_model('guangzhou')
ShanghaiScenicSpot = create_city_model('shanghai')