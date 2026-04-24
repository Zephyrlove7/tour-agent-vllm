import os
from typing import List, Dict, Any, Optional
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from config.database import SessionLocal
from services.city_db_service import CityDBService
import logging

logger = logging.getLogger(__name__)


class RAGService:
    """RAG检索服务"""

    def __init__(self, embedding_model: str = "BAAI/bge-small-zh-v1.5"):
        try:
            self.embeddings = HuggingFaceEmbeddings(
                model_name=embedding_model,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            self.embeddings_available = True
            logger.info(f"HuggingFace嵌入模型初始化成功: {embedding_model}")
        except Exception as e:
            logger.error(f"HuggingFace嵌入模型初始化失败: {e}")
            # 为了兼容性，保留embeddings为None，但向量检索将不可用
            self.embeddings = None
            self.embeddings_available = False

        self.vectorstores = {}  # 按城市存储向量库
        self.db_service = CityDBService()
        self.persist_directory = "./chroma_db"

        # 确保目录存在
        os.makedirs(self.persist_directory, exist_ok=True)

    def get_vectorstore(self, city: str):
        """获取城市对应的向量库"""
        if city not in self.vectorstores:
            if not self.embeddings_available:
                # 如果没有嵌入模型，返回一个模拟的向量库
                class MockVectorStore:
                    def similarity_search_with_score(self, *args, **kwargs):
                        return []
                    def add_documents(self, *args, **kwargs):
                        pass
                    def persist(self, *args, **kwargs):
                        pass

                self.vectorstores[city] = MockVectorStore()
            else:
                # 每个城市有自己的向量库目录
                city_persist = os.path.join(self.persist_directory, city)
                os.makedirs(city_persist, exist_ok=True)

                self.vectorstores[city] = Chroma(
                    collection_name=f"{city}_knowledge",
                    embedding_function=self.embeddings,
                    persist_directory=city_persist
                )
        return self.vectorstores[city]

    def index_city_data(self, city: str):
        """为城市数据建立索引"""
        try:
            # 从数据库获取所有景点
            model = self.db_service.get_city_model(city)
            db = SessionLocal()
            spots = db.query(model).all()

            documents = []
            for spot in spots:
                # 创建文档内容
                content = f"""
景点名称：{spot.spot_name}
所在区域：{spot.district}
详细地址：{spot.location}
开放时间：{spot.opening_hours}
门票价格：{spot.ticket_price}元（备注：{spot.ticket_note}）
景点类别：{spot.category}
交通方式：{spot.traffic}
详细介绍：{spot.description}
                """

                doc = Document(
                    page_content=content,
                    metadata={
                        "city": city,
                        "spot_name": spot.spot_name,
                        "district": spot.district,
                        "category": spot.category,
                        "source": "database"
                    }
                )
                documents.append(doc)

            # 文本分割
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=50
            )
            splits = text_splitter.split_documents(documents)

            # 添加到向量库
            vectorstore = self.get_vectorstore(city)
            vectorstore.add_documents(splits)
            vectorstore.persist()

            logger.info(f"成功为城市 {city} 索引 {len(splits)} 个文档片段")
            return len(splits)

        except Exception as e:
            logger.error(f"索引城市数据失败: {e}")
            return 0
        finally:
            db.close()

    def expand_query(self, question: str) -> str:
        """扩展查询：基于问题类型添加相关关键词"""
        # 定义问题类型和扩展关键词
        query_types = {
            "景点": ["景点", "景区", "旅游", "游玩", "观光", "名胜", "古迹"],
            "美食": ["美食", "小吃", "特产", "餐厅", "饭店", "餐馆", "味道", "好吃"],
            "交通": ["交通", "路线", "怎么去", "怎么走", "导航", "公交", "地铁", "自驾", "打车"],
            "住宿": ["住宿", "酒店", "宾馆", "旅馆", "民宿", "住哪里", "住宿推荐"],
            "天气": ["天气", "气候", "温度", "预报", "穿衣", "季节"],
            "门票": ["门票", "价格", "费用", "票价", "免费", "优惠", "折扣"],
            "开放时间": ["开放", "时间", "营业", "几点开门", "几点关门", "时段"],
            "历史": ["历史", "故事", "背景", "由来", "传说", "文化"],
            "攻略": ["攻略", "建议", "推荐", "怎么玩", "行程", "安排", "计划"]
        }

        # 检测问题类型
        detected_types = []
        expanded_query = question

        for qtype, keywords in query_types.items():
            for keyword in keywords:
                if keyword in question:
                    if qtype not in detected_types:
                        detected_types.append(qtype)
                    break

        # 添加类型相关的扩展词
        if detected_types:
            # 为每个检测到的类型添加额外关键词
            extra_keywords = []
            for qtype in detected_types:
                if qtype == "景点":
                    extra_keywords.extend(["介绍", "特色", "看点"])
                elif qtype == "美食":
                    extra_keywords.extend(["推荐", "必吃", "招牌"])
                elif qtype == "交通":
                    extra_keywords.extend(["方式", "路线", "距离", "时间"])
                elif qtype == "住宿":
                    extra_keywords.extend(["推荐", "价格", "位置"])
                elif qtype == "门票":
                    extra_keywords.extend(["多少钱", "票价", "预订"])

            if extra_keywords:
                expanded_query = f"{question} {' '.join(extra_keywords)}"

        # 添加通用的旅游相关词
        generic_travel_words = ["旅游", "旅行", "游玩", "攻略"]
        if not any(word in question for word in generic_travel_words):
            expanded_query = f"{expanded_query} 旅游"

        logger.debug(f"查询扩展: '{question}' -> '{expanded_query}'")
        return expanded_query

    def _calculate_document_relevance(self, doc, score: float, original_query: str) -> float:
        """计算文档综合相关性得分（考虑相似度分数和元数据匹配）"""
        # 基础分数：假设score越低越相关，转换为0-1的分数（1最相关）
        # 注意：不同的嵌入模型可能有不同的分数范围，这里假设欧氏距离
        base_score = max(0, 1 - min(score, 2.0) / 2.0)  # 假设分数在0-2之间

        content = doc.page_content.lower()
        metadata = doc.metadata
        original_query_lower = original_query.lower()

        # 元数据匹配加分
        metadata_bonus = 0.0

        # 检查景点名称是否在查询中
        spot_name = metadata.get('spot_name', '').lower()
        if spot_name and any(word in original_query_lower for word in spot_name.split()):
            metadata_bonus += 0.3

        # 检查类别匹配
        category = metadata.get('category', '').lower()
        query_categories = ['景点', '美食', '住宿', '交通', '门票', '天气', '历史']
        for cat in query_categories:
            if cat in original_query_lower and cat in category:
                metadata_bonus += 0.2
                break

        # 内容关键词匹配
        important_keywords = ['门票', '价格', '开放时间', '地址', '怎么去', '交通', '美食', '推荐']
        for keyword in important_keywords:
            if keyword in original_query_lower and keyword in content:
                metadata_bonus += 0.1
                break

        # 综合得分（基础分 + 元数据加分，不超过1.0）
        total_score = min(1.0, base_score + metadata_bonus)

        logger.debug(f"文档相关性: 基础分={base_score:.2f}, 元数据加分={metadata_bonus:.2f}, 总分={total_score:.2f}")
        return total_score

    def retrieve(self, city: str, question: str, k: int = 3) -> str:
        """检索相关信息（增强版：查询扩展 + 智能排序）"""
        try:
            vectorstore = self.get_vectorstore(city)

            # 1. 查询扩展
            expanded_query = self.expand_query(question)

            # 2. 检索更多结果进行重排序
            # 检索2k个结果，然后进行智能排序
            initial_k = k * 2
            raw_results = vectorstore.similarity_search_with_score(
                expanded_query,
                k=initial_k,
                filter={"city": city}
            )

            if not raw_results:
                return f"（{city}的{self._get_agent_name(city)}：这个问题我还没收录，给您讲讲别的吧~）"

            # 3. 计算每个文档的综合相关性得分
            scored_docs = []
            for doc, similarity_score in raw_results:
                relevance_score = self._calculate_document_relevance(doc, similarity_score, question)
                scored_docs.append({
                    'doc': doc,
                    'similarity_score': similarity_score,
                    'relevance_score': relevance_score,
                    'content': doc.page_content,
                    'metadata': doc.metadata
                })

            # 4. 按相关性得分排序
            scored_docs.sort(key=lambda x: x['relevance_score'], reverse=True)

            # 5. 过滤低相关性结果（阈值0.3）
            relevant_docs = [item for item in scored_docs if item['relevance_score'] >= 0.3]

            if not relevant_docs:
                logger.info(f"无高相关性结果，返回最相关的{k}个")
                relevant_docs = scored_docs[:k]

            # 6. 只保留前k个结果
            final_docs = relevant_docs[:k]

            # 7. 构建上下文字符串
            context_parts = []
            for i, item in enumerate(final_docs, 1):
                doc = item['doc']
                metadata = doc.metadata
                relevance_score = item['relevance_score']

                # 添加相关性指示
                relevance_indicator = "★" * int(relevance_score * 5)  # 1-5星

                context_parts.append(
                    f"【参考资料{i}】{relevance_indicator}\n"
                    f"景点：{metadata.get('spot_name', '未知')}\n"
                    f"区域：{metadata.get('district', '未知')}\n"
                    f"类别：{metadata.get('category', '未知')}\n"
                    f"内容：{doc.page_content[:300]}{'...' if len(doc.page_content) > 300 else ''}"
                )

            context = "\n\n---\n\n".join(context_parts)

            # 记录检索统计
            logger.info(f"RAG检索完成: 城市={city}, 原始查询='{question}', 扩展查询='{expanded_query}', "
                       f"检索到{len(raw_results)}个结果, 保留{len(final_docs)}个, 最高相关性={final_docs[0]['relevance_score']:.2f}")

            return context

        except Exception as e:
            logger.error(f"RAG检索失败: {e}")
            return f"（{self._get_agent_name(city)}：哎呀，知识库暂时连不上了，咱们换个话题吧）"

    def _get_agent_name(self, city: str) -> str:
        """获取智能体名称（简化版）"""
        name_map = {
            "beijing": "京格格",
            "xian": "秦大叔",
            "hangzhou": "龙井仙子",
            "chengdu": "熊猫阿宝",
            "guangzhou": "阿广",
            "shanghai": "申小姐"
        }
        return name_map.get(city, "本智能体")

    def hybrid_search(self, city: str, question: str, k: int = 3) -> List[Dict]:
        """混合搜索（向量+关键词）"""
        try:
            # 向量检索
            vectorstore = self.get_vectorstore(city)
            vector_results = vectorstore.similarity_search_with_score(
                question,
                k=k,
                filter={"city": city}
            )

            # 关键词检索（从数据库）
            db_results = self.db_service.search_spots(city, question, limit=2)

            # 合并结果
            combined = []

            # 添加向量结果
            for doc, score in vector_results:
                combined.append({
                    "type": "vector",
                    "content": doc.page_content[:200],
                    "metadata": doc.metadata,
                    "score": float(score)
                })

            # 添加数据库结果
            for spot in db_results:
                combined.append({
                    "type": "database",
                    "content": spot['description'],
                    "metadata": {
                        "spot_name": spot['spot_name'],
                        "category": spot['category']
                    },
                    "score": 0.8  # 默认分数
                })

            # 按分数排序
            combined.sort(key=lambda x: x['score'])

            return combined[:k]

        except Exception as e:
            logger.error(f"混合搜索失败: {e}")
            return []
# Auto-generated: services/rag_service.py
