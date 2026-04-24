"""
地区识别与智能体映射服务
负责从用户输入中提取城市关键词，并映射到对应的智能体
"""

import re
import logging
from typing import List, Optional, Dict, Tuple
from config.agents import AGENT_ROSTER, get_agent_config

logger = logging.getLogger(__name__)


class RegionService:
    """地区识别服务"""

    def __init__(self):
        # 构建城市到智能体的映射（包含别名）
        self.city_to_agent = self._build_city_mapping()

        # 城市关键词及其权重（主要城市权重高）
        self.city_keywords = self._build_city_keywords()

    def _build_city_mapping(self) -> Dict[str, str]:
        """构建城市到智能体的映射表（包含别名）"""
        mapping = {}

        for agent_id, config in AGENT_ROSTER.items():
            city_name = config["city_name"]

            # 主要映射：城市名 -> 智能体ID
            mapping[city_name] = agent_id

            # 别名映射（根据城市特色添加）
            if city_name == "北京":
                mapping.update({
                    "帝都": agent_id,
                    "北平": agent_id,
                    "京城": agent_id,
                    "故宫": agent_id,
                    "天安门": agent_id,
                })
            elif city_name == "西安":
                mapping.update({
                    "长安": agent_id,
                    "古城": agent_id,
                    "兵马俑": agent_id,
                    "大雁塔": agent_id,
                })
            elif city_name == "杭州":
                mapping.update({
                    "杭城": agent_id,
                    "西湖": agent_id,
                    "龙井": agent_id,
                })
            elif city_name == "成都":
                mapping.update({
                    "蓉城": agent_id,
                    "熊猫": agent_id,
                    "宽窄巷子": agent_id,
                })
            elif city_name == "广州":
                mapping.update({
                    "羊城": agent_id,
                    "花城": agent_id,
                    "粤": agent_id,
                })
            elif city_name == "上海":
                mapping.update({
                    "沪": agent_id,
                    "申城": agent_id,
                    "魔都": agent_id,
                })
            elif city_name == "重庆":
                mapping.update({
                    "山城": agent_id,
                    "渝": agent_id,
                    "洪崖洞": agent_id,
                })
            elif city_name == "昆明":
                mapping.update({
                    "春城": agent_id,
                    "滇": agent_id,
                })
            elif city_name == "桂林":
                mapping.update({
                    "桂": agent_id,
                    "漓江": agent_id,
                })
            elif city_name == "三亚":
                mapping.update({
                    "鹿城": agent_id,
                    "天涯海角": agent_id,
                })
            elif city_name == "丽江":
                mapping.update({
                    "丽": agent_id,
                    "玉龙雪山": agent_id,
                })
            elif city_name == "西双版纳":
                mapping.update({
                    "版纳": agent_id,
                    "傣族": agent_id,
                })
            elif city_name == "张家界":
                mapping.update({
                    "张": agent_id,
                    "武陵源": agent_id,
                })

        return mapping

    def _build_city_keywords(self) -> List[Tuple[str, int]]:
        """构建城市关键词列表（城市名, 权重）"""
        keywords = []

        # 主要城市权重高
        for city_name in self.city_to_agent.keys():
            weight = 10 if len(city_name) <= 3 else 5  # 短名称权重更高
            keywords.append((city_name, weight))

        # 添加省份关键词（权重较低）
        provinces = {
            "北京": 8, "上海": 8, "天津": 8, "重庆": 8,
            "河北": 5, "山西": 5, "辽宁": 5, "吉林": 5, "黑龙江": 5,
            "江苏": 5, "浙江": 5, "安徽": 5, "福建": 5, "江西": 5,
            "山东": 5, "河南": 5, "湖北": 5, "湖南": 5, "广东": 5,
            "海南": 5, "四川": 5, "贵州": 5, "云南": 5, "陕西": 5,
            "甘肃": 5, "青海": 5, "台湾": 5, "内蒙古": 5,
            "广西": 5, "西藏": 5, "宁夏": 5, "新疆": 5
        }

        for province, weight in provinces.items():
            keywords.append((province, weight))

        return keywords

    def extract_city_keywords(self, text: str) -> List[str]:
        """
        从用户输入中提取城市关键词

        参数:
            text: 用户输入的文本

        返回:
            提取到的城市关键词列表（按匹配强度排序）
        """
        if not text or not text.strip():
            return []

        text = text.lower()
        found_cities = []

        # 第一轮：精确匹配（城市名、别名）
        for city_name, agent_id in self.city_to_agent.items():
            if city_name.lower() in text:
                # 计算匹配分数：基础分 + 长度权重
                score = 10 + (10 - min(len(city_name), 10))
                found_cities.append((city_name, score, agent_id))

        # 第二轮：模糊匹配（包含关系）
        if not found_cities:
            for city_name, agent_id in self.city_to_agent.items():
                city_lower = city_name.lower()
                # 检查是否包含城市名的一部分（至少2个字符）
                for i in range(len(city_lower) - 1):
                    substring = city_lower[i:i+2]
                    if substring in text and len(city_name) <= 4:  # 短城市名才用模糊匹配
                        score = 5
                        found_cities.append((city_name, score, agent_id))
                        break

        # 第三轮：省份匹配
        provinces = ["北京", "上海", "天津", "重庆", "河北", "山西", "辽宁", "吉林", "黑龙江",
                    "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南",
                    "广东", "海南", "四川", "贵州", "云南", "陕西", "甘肃", "青海", "台湾",
                    "内蒙古", "广西", "西藏", "宁夏", "新疆"]

        for province in provinces:
            if province.lower() in text:
                # 找到该省份下的城市
                for city_name, agent_id in self.city_to_agent.items():
                    # 简单映射：北京->北京，广东->广州等
                    if (province == "北京" and city_name == "北京") or \
                       (province == "上海" and city_name == "上海") or \
                       (province == "天津" and city_name == "天津") or \
                       (province == "重庆" and city_name == "重庆") or \
                       (province == "广东" and city_name == "广州") or \
                       (province == "浙江" and city_name == "杭州") or \
                       (province == "四川" and city_name == "成都") or \
                       (province == "陕西" and city_name == "西安") or \
                       (province == "云南" and city_name == "昆明"):
                        score = 7
                        found_cities.append((city_name, score, agent_id))
                        break

        # 按分数排序并去重
        if found_cities:
            # 按分数降序排序
            found_cities.sort(key=lambda x: x[1], reverse=True)

            # 去重（相同城市取最高分）
            unique_cities = {}
            for city_name, score, agent_id in found_cities:
                if city_name not in unique_cities or score > unique_cities[city_name][0]:
                    unique_cities[city_name] = (score, agent_id)

            # 返回城市名列表
            return list(unique_cities.keys())

        return []

    def map_to_agent(self, city_keyword: str) -> Optional[str]:
        """
        将城市关键词映射到智能体ID

        参数:
            city_keyword: 城市关键词

        返回:
            智能体ID，如果找不到则返回None
        """
        return self.city_to_agent.get(city_keyword)

    def _analyze_question_intent(self, question: str) -> Dict[str, bool]:
        """分析问题意图，返回意图分类字典"""
        question_lower = question.lower()
        intent = {
            'transportation': False,  # 交通/路线
            'attraction': False,      # 景点信息
            'food': False,            # 美食
            'accommodation': False,   # 住宿
            'ticket': False,          # 门票
            'weather': False,         # 天气
            'history': False,         # 历史
            'comparison': False,      # 城市比较
            'transfer': False         # 明确提到转接
        }

        # 交通/路线意图
        transport_keywords = ['怎么去', '怎么走', '路线', '导航', '交通', '公交', '地铁', '自驾', '打车', '飞机', '火车', '高铁']
        if any(kw in question_lower for kw in transport_keywords):
            intent['transportation'] = True

        # 景点意图
        attraction_keywords = ['景点', '景区', '名胜', '古迹', '公园', '博物馆', '乐园', '玩什么', '哪里玩']
        if any(kw in question_lower for kw in attraction_keywords):
            intent['attraction'] = True

        # 美食意图
        food_keywords = ['美食', '小吃', '特产', '餐厅', '饭店', '餐馆', '吃什么', '哪里吃', '特色菜', '好吃的']
        if any(kw in question_lower for kw in food_keywords):
            intent['food'] = True

        # 住宿意图
        accommodation_keywords = ['住宿', '酒店', '宾馆', '旅馆', '民宿', '住哪里', '住宿推荐', '哪里住']
        if any(kw in question_lower for kw in accommodation_keywords):
            intent['accommodation'] = True

        # 门票意图
        ticket_keywords = ['门票', '价格', '票价', '多少钱', '费用', '免费', '优惠']
        if any(kw in question_lower for kw in ticket_keywords):
            intent['ticket'] = True

        # 天气意图
        weather_keywords = ['天气', '气候', '温度', '预报', '下雨', '下雪', '冷', '热']
        if any(kw in question_lower for kw in weather_keywords):
            intent['weather'] = True

        # 历史意图
        history_keywords = ['历史', '故事', '背景', '由来', '传说', '文化', '历史意义']
        if any(kw in question_lower for kw in history_keywords):
            intent['history'] = True

        # 城市比较意图（提到多个城市）
        comparison_keywords = ['哪个好', '比较', '对比', 'vs', '还是', '哪个更', '区别']
        if any(kw in question_lower for kw in comparison_keywords):
            intent['comparison'] = True

        # 转接意图（明确提到转接）
        transfer_keywords = ['转接', '转给', '转到', '换一个', '换到']
        if any(kw in question_lower for kw in transfer_keywords):
            intent['transfer'] = True

        # 如果没有明确意图，默认可能是景点意图
        if not any(intent.values()) and len(question_lower) > 3:
            intent['attraction'] = True  # 默认假设是景点查询

        return intent

    def _should_transfer_for_intent(self, intent: Dict[str, bool], current_city: str, mentioned_city: str) -> bool:
        """根据意图判断是否需要转接"""
        # 1. 明确要求转接 -> 转接
        if intent['transfer']:
            return True

        # 2. 交通意图 -> 通常不需要转接（当前城市导游可以回答交通问题）
        if intent['transportation']:
            # 如果是"从A到B"的交通问题，A是当前城市，B是其他城市，不需要转接
            # 但如果是"B的交通怎么样"，可能需要转接
            return False  # 保守起见，交通问题不自动转接

        # 3. 天气意图 -> 如果问的是当前城市天气，不需要转接；其他城市天气需要转接
        if intent['weather']:
            # 假设天气查询都需要当地导游
            return True

        # 4. 景点、美食、住宿、门票、历史意图 -> 需要当地导游
        if intent['attraction'] or intent['food'] or intent['accommodation'] or intent['ticket'] or intent['history']:
            return True

        # 5. 城市比较意图 -> 可能需要多个导游，但先不自动转接
        if intent['comparison']:
            return False  # 暂不自动转接

        # 默认：需要转接
        return True

    def get_agent_city(self, agent_id: str) -> Optional[str]:
        """
        获取智能体所在的城市

        参数:
            agent_id: 智能体ID

        返回:
            城市名称，如果找不到则返回None
        """
        config = get_agent_config(agent_id)
        return config.get("city_name") if config else None

    def should_transfer(self, current_agent_id: str, question: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        判断是否需要转接（增强版：基于意图分析）

        参数:
            current_agent_id: 当前智能体ID
            question: 用户问题

        返回:
            (是否需要转接, 建议转接的城市, 建议转接的智能体ID)
        """
        # 1. 提取问题中的城市关键词
        city_keywords = self.extract_city_keywords(question)

        if not city_keywords:
            return False, None, None

        # 2. 获取当前智能体的城市
        current_city = self.get_agent_city(current_agent_id)

        # 3. 分析问题意图
        intent = self._analyze_question_intent(question)
        logger.debug(f"问题意图分析: {question} -> {intent}")

        # 4. 收集所有提到的非当前城市
        candidate_cities = []
        for city in city_keywords:
            if city != current_city:
                target_agent_id = self.map_to_agent(city)
                if target_agent_id and target_agent_id != current_agent_id:
                    candidate_cities.append({
                        'city': city,
                        'agent_id': target_agent_id,
                        'needs_transfer': self._should_transfer_for_intent(intent, current_city, city)
                    })

        if not candidate_cities:
            return False, None, None

        # 5. 选择最合适的转接目标
        # 优先选择需要转接的城市
        transfer_candidates = [c for c in candidate_cities if c['needs_transfer']]

        if not transfer_candidates:
            # 没有需要转接的城市，但如果有多个城市提到，选择第一个作为潜在转接目标
            if len(candidate_cities) > 0:
                best_candidate = candidate_cities[0]
                logger.info(f"意图分析建议不转接，但提到其他城市: {best_candidate['city']}")
                # 即使不需要转接，也记录日志供分析
                return False, best_candidate['city'], best_candidate['agent_id']
            return False, None, None

        # 6. 如果有多个需要转接的城市，选择第一个
        best_candidate = transfer_candidates[0]

        logger.info(f"检测到需要转接: 当前{current_city}({current_agent_id}) -> {best_candidate['city']}({best_candidate['agent_id']})")
        logger.info(f"转接原因: 意图={intent}")

        return True, best_candidate['city'], best_candidate['agent_id']

    def get_transfer_suggestion(self, current_agent_id: str, target_city: str, target_agent_id: str) -> str:
        """
        生成转接建议话术

        参数:
            current_agent_id: 当前智能体ID
            target_city: 目标城市
            target_agent_id: 目标智能体ID

        返回:
            转接建议文本
        """
        current_config = get_agent_config(current_agent_id)
        target_config = get_agent_config(target_agent_id)

        if not current_config or not target_config:
            return f"您提到了{target_city}，我是{current_config['city_name'] if current_config else '当前'}的导游。需要转接给{target_city}的导游吗？"

        current_name = current_config["name"]
        current_city = current_config["city_name"]
        target_name = target_config["name"]

        # 根据不同智能体风格生成话术
        if current_city == "北京":
            return f"呦，您提到{target_city}了！本格格是{current_city}的，{target_city}的事儿得问{target_name}。您需要转接过去吗？"
        elif current_city == "西安":
            return f"俺是{current_name}！您问{target_city}的事儿？那得找{target_name}。要转接不？"
        elif current_city == "杭州":
            return f"客官问到{target_city}了~奴家是{current_city}的{current_name}，{target_city}的{target_name}更了解些。要转接吗？"
        elif current_city == "成都":
            return f"巴适！你问{target_city}啊？我是{current_city}的{current_name}，{target_name}更熟{target_city}。转接过去耍哈？"
        else:
            return f"您提到了{target_city}，我是{current_city}的{current_name}。需要转接给{target_city}的{target_name}吗？"


# 创建全局实例
region_service = RegionService()