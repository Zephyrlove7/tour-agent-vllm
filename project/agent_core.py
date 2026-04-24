from typing import TypedDict, List, Optional, Dict, Any
import logging
import os
import threading
import asyncio

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph
from langgraph.checkpoint.memory import MemorySaver
from config.agents import AGENT_ROSTER, get_agent_config
from config.prompts import SYSTEM_PROMPT_TEMPLATE

try:
    from services.rag_service import RAGService
except Exception as e:
    RAGService = None
    logging.getLogger(__name__).warning(f"RAGService 导入失败，临时禁用 RAG: {e}")

from services.search_service import SearchService
from services.map_service import AmapService
from services.voice_service import VoiceService
from services.city_db_service import CityDBService
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

# 导入配置
try:
    from config.settings import settings
except ImportError as e:
    logger.error(f"导入配置失败: {e}")
    raise

# 初始化LLM
deepseek_api_key = settings.deepseek_api_key.get_secret_value()
deepseek_api_base = settings.deepseek_api_base
deepseek_model = settings.deepseek_model

# 使用DeepSeek（OpenAI兼容API）
try:
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(
        api_key=deepseek_api_key,
        base_url=deepseek_api_base,
        model=deepseek_model,
        temperature=0.6,
        timeout=30
    )
    logger.info(f"使用DeepSeek LLM: {deepseek_model}, API基础URL: {deepseek_api_base}")
except ImportError:
    raise ImportError("langchain_openai 未安装，请运行: pip install langchain-openai")
except Exception as e:
    raise RuntimeError(f"初始化DeepSeek LLM失败: {e}")

# 初始化服务
if RAGService is not None:
    try:
        rag_service = RAGService()
    except Exception as e:
        logger.warning(f"RAGService 初始化失败，临时禁用 RAG: {e}")
        rag_service = None
else:
    rag_service = None

search_service = SearchService()
map_service = AmapService()
voice_service = VoiceService()
db_service = CityDBService()


# ================= 新增：安全运行异步代码的辅助函数 =================
def run_async_in_thread(coro):
    """
    在独立线程中安全运行异步函数，完美避开 FastAPI 的事件循环冲突
    """
    result = None
    err = None

    def _runner():
        nonlocal result, err
        # 为新线程创建一个全新的事件循环
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(coro)
        except Exception as e:
            err = e
        finally:
            loop.close()

    t = threading.Thread(target=_runner)
    t.start()
    t.join()  # 等待异步任务执行完毕

    if err:
        raise err
    return result


# ===================================================================


class AgentState(TypedDict):
    """智能体状态"""
    question: str
    city: str
    city_name: str
    role: str
    name: str
    style: str
    context: str  # RAG资料
    search_results: str  # 搜索结果
    map_info: str  # 地图信息
    answer: str
    suggestions: List[str]
    history: List[Dict[str, str]]  # 对话历史
    use_search: bool  # 是否使用实时搜索
    user_location: Optional[Dict[str, float]]  # 用户位置
    transfer_context: str  # 转接上下文


def retrieve_node(state: AgentState):
    """节点1：RAG检索"""
    question = state["question"]
    city = state["city"]

    logger.info(f"--- [RAG] {state['name']} 正在检索: '{question}' ---")

    # 从向量库检索
    context = ""
    if rag_service is not None:
        try:
            context = rag_service.retrieve(city, question, k=3)
        except Exception as e:
            logger.warning(f"RAG 检索失败，继续走数据库兜底: {e}")
            context = ""

    # 同时从数据库检索（作为补充）
    db_results = db_service.search_spots(city, question, limit=2)
    if db_results:
        db_context = "\n\n【数据库信息】\n"
        for spot in db_results:
            db_context += f"- {spot['spot_name']}: {spot['description'][:100]}...\n"
        context += db_context

    return {"context": context}


def search_node(state: AgentState):
    """节点2：实时搜索"""
    if not state.get("use_search", False):
        return {"search_results": ""}

    question = state["question"]
    city_name = state["city_name"]

    logger.info(f"--- [搜索] {state['name']} 正在搜索实时信息 ---")

    search_query = f"{city_name} {question}"

    try:
        # 使用隔离线程安全调用异步搜索服务
        results = run_async_in_thread(search_service.search(search_query, num=3))
        if results:
            return {"search_results": search_service.format_results(results)}
        else:
            return {"search_results": ""}
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        return {"search_results": ""}


def map_node(state: AgentState):
    """节点3：地图信息查询"""
    question = state["question"]
    user_location = state.get("user_location")
    map_info = ""
    map_keywords = ["怎么去", "路线", "导航", "在哪里", "附近", "周边", "地址", "怎么走"]

    if any(kw in question for kw in map_keywords):
        logger.info(f"--- [地图] {state['name']} 正在查询位置信息 ---")
        try:
            if "怎么去" in question or "路线" in question or "导航" in question:
                pass  # 后续可实现复杂路线规划
            elif "附近" in question or "周边" in question:
                if user_location:
                    # 使用隔离线程安全调用异步地图服务
                    results = run_async_in_thread(
                        map_service.around_search(
                            user_location["lat"],
                            user_location["lng"],
                            keywords=question.replace("附近", "").replace("周边", "")
                        )
                    )
                    map_info = map_service.format_map_info(results, "nearby")
        except Exception as e:
            logger.error(f"地图查询失败: {e}")

    return {"map_info": map_info}


def _format_multimodal_context(context: str, search_results: str, map_info: str, question: str) -> tuple[str, str, str]:
    """
    格式化多模态上下文信息，返回三个独立但优化后的信息字符串

    参数:
        context: RAG检索结果
        search_results: 实时搜索结果
        map_info: 地图位置信息
        question: 用户问题

    返回:
        (formatted_context, formatted_search_results, formatted_map_info)
        每个都是格式化后的字符串，可能为空
    """
    # 1. 格式化地图信息
    formatted_map = ""
    if map_info and map_info.strip():
        # 简化地图信息，只保留关键点
        if "【周边信息】" in map_info:
            lines = map_info.split('\n')
            simplified = []
            count = 0
            for line in lines:
                if line.strip() and not line.startswith("【"):
                    if count < 3:
                        simplified.append(line)
                        count += 1
                elif line.startswith("【周边信息】"):
                    simplified.append(line)
            map_info = '\n'.join(simplified)
        formatted_map = f"🗺️ 地图信息:\n{map_info}"

    # 2. 格式化上下文（RAG检索结果）
    formatted_context = ""
    if context and context.strip():
        # 如果上下文很长，进行摘要
        if len(context) > 800:
            lines = context.split('\n')
            important_lines = []
            for line in lines:
                if any(keyword in line for keyword in ['门票', '价格', '开放时间', '地址', '怎么去', '交通']):
                    important_lines.append(line)
                if len(important_lines) >= 5:
                    break
            if len(important_lines) < 3:
                important_lines = lines[:5]
            context = '\n'.join(important_lines) + "\n...(更多信息请具体询问)"
        formatted_context = f"📚 景点资料:\n{context}"

        # 根据问题类型添加指导（添加到上下文中）
        if "怎么去" in question or "路线" in question:
            formatted_context += "\n\n💡 提示：如需详细路线导航，请提供您的当前位置。"
        elif "门票" in question or "价格" in question:
            formatted_context += "\n\n💡 提示：门票价格可能变化，建议出行前核实。"
        elif "附近" in question or "周边" in question:
            formatted_context += "\n\n💡 提示：以上是附近地点信息，距离仅供参考。"

    # 3. 格式化搜索结果
    formatted_search = ""
    if search_results and search_results.strip():
        formatted_search = f"🔍 最新信息:\n{search_results}"

    return formatted_context, formatted_search, formatted_map

def generate_node(state: AgentState):
    """节点4：生成回答（增强版：优化多模态信息整合）"""
    logger.info(f"--- [LLM] {state['name']} 正在思考 ---")

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT_TEMPLATE),
        *[(msg["role"], msg["content"]) for msg in state.get("history", [])[-5:]],
        ("user", "{question}")
    ])

    chain = prompt | llm | StrOutputParser()

    full_context = state["context"]
    transfer_context = state.get("transfer_context", "")
    if transfer_context:
        full_context = f"【转接上下文】\n{transfer_context}\n\n【本地知识库】\n{full_context}"

    # 格式化多模态信息源
    formatted_context, formatted_search, formatted_map = _format_multimodal_context(
        context=full_context,
        search_results=state.get("search_results", ""),
        map_info=state.get("map_info", ""),
        question=state["question"]
    )

    # 重试机制：最多重试2次
    max_retries = 2
    response = None
    last_exception = None

    for attempt in range(max_retries + 1):  # 0,1,2
        try:
            response = chain.invoke({
                "role": state["role"],
                "name": state["name"],
                "city": state["city"],
                "city_name": state["city_name"],
                "style": state["style"],
                "context": formatted_context,
                "search_results": formatted_search,
                "map_info": formatted_map,
                "question": state["question"]
            })
            # 成功则跳出循环
            break
        except Exception as e:
            last_exception = e
            logger.warning(f"LLM生成失败 (尝试 {attempt+1}/{max_retries+1}): {e}")
            if attempt < max_retries:
                # 等待后重试
                import time
                time.sleep(1)  # 简单等待1秒
                continue

    if response is None:
        # 所有重试都失败，降级处理
        logger.error(f"LLM生成最终失败: {last_exception}")
        logger.warning("LLM服务降级：返回缓存的通用回答")
        response = (
            f"作为{state['city_name']}的{state['role']}{state['name']}，"
            f"我注意到AI服务暂时不可用。"
            f"根据我的本地知识：{full_context[:200]}..."
            f"\n\n建议您稍后再试，或直接查询景点信息。"
        )

    suggestions = create_suggestions(state["question"], state["city_name"])
    return {"answer": response, "suggestions": suggestions}


def create_suggestions(question: str, city: str) -> List[str]:
    """生成推荐问题"""
    if "景点" in question or "玩" in question:
        return [f"{city}有哪些必去的景点？", f"{city}门票价格是多少？", f"{city}开放时间是什么时候？"]
    elif "美食" in question or "吃" in question:
        return [f"{city}有什么特色小吃？", f"{city}推荐的美食街", f"{city}老字号餐馆"]
    elif "怎么去" in question or "路线" in question:
        return [f"{city}怎么坐公交？", f"{city}自驾路线", f"{city}附近的地标"]
    else:
        return [f"{city}今天天气", f"{city}有什么好玩的", f"怎么去{city}市中心"]


def build_agent_graph():
    """构建智能体图"""
    workflow = StateGraph(AgentState)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("search", search_node)
    workflow.add_node("map", map_node)
    workflow.add_node("generate", generate_node)

    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "search")
    workflow.add_edge("search", "map")
    workflow.add_edge("map", "generate")
    workflow.set_finish_point("generate")

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)


agent_app = build_agent_graph()


def get_chat_response(user_input: str, agent_id: str = "agent_beijing",
                      use_search: bool = False, user_location: Optional[Dict] = None,
                      session_id: str = "default", transfer_context: Optional[str] = None) -> Dict[str, Any]:
    config = get_agent_config(agent_id)

    inputs = {
        "question": user_input,
        "city": config["city"],
        "city_name": config["city_name"],
        "role": config["role"],
        "name": config["name"],
        "style": config["style"],
        "context": "",
        "search_results": "",
        "map_info": "",
        "answer": "",
        "suggestions": [],
        "history": [],
        "use_search": use_search,
        "user_location": user_location,
        "transfer_context": transfer_context or ""
    }

    try:
        result = agent_app.invoke(
            inputs,
            config={"configurable": {"thread_id": session_id}}
        )

        voice_url = None
        if result.get("answer"):
            try:
                # 使用隔离线程安全调用异步语音合成
                voice_url = run_async_in_thread(
                    voice_service.text_to_speech(
                        result["answer"][:200],
                        agent_id
                    )
                )
            except Exception as e:
                logger.error(f"语音合成失败: {e}")

        return {
            "reply": result["answer"],
            "context": result.get("context", ""),
            "search_results": result.get("search_results", ""),
            "map_info": result.get("map_info", ""),
            "avatar_info": {
                "name": config["name"],
                "model_id": config["avatar_model"],
                "city": config["city_name"]
            },
            "voice_url": voice_url,
            "suggestions": result.get("suggestions", [])
        }

    except Exception as e:
        logger.error(f"智能体运行失败: {e}")
        return {
            "reply": f"抱歉，{config['name']}这会儿有点忙，请稍后再试~",
            "context": "",
            "search_results": "",
            "map_info": "",
            "avatar_info": {
                "name": config["name"],
                "model_id": config["avatar_model"],
                "city": config["city_name"]
            },
            "voice_url": None,
            "suggestions": []
        }


# ================= 新增：智能体上下文理解增强函数 =================

def summarize_dialogue_history(history: List[Dict[str, str]], max_length: int = 300) -> str:
    """
    摘要对话历史，提取关键信息

    参数:
        history: 对话历史列表，每个元素为{"role": "user"/"assistant", "content": "内容"}
        max_length: 摘要最大长度

    返回:
        摘要文本
    """
    if not history:
        return ""

    # 提取关键对话回合（最近3-5轮）
    recent_history = history[-5:] if len(history) > 5 else history

    summary_parts = []

    for i, turn in enumerate(recent_history):
        role = "用户" if turn["role"] == "user" else "智能体"
        content = turn["content"][:100] + "..." if len(turn["content"]) > 100 else turn["content"]

        # 识别关键信息：景点名、时间、价格等
        key_phrases = []
        if any(keyword in turn["content"] for keyword in ["门票", "价格", "多少钱"]):
            key_phrases.append("价格信息")
        if any(keyword in turn["content"] for keyword in ["怎么去", "路线", "交通"]):
            key_phrases.append("交通信息")
        if any(keyword in turn["content"] for keyword in ["开放时间", "几点", "时间"]):
            key_phrases.append("时间信息")

        if key_phrases:
            summary_parts.append(f"{role}提到了{', '.join(key_phrases)}")

    # 如果没有提取到关键信息，生成简单摘要
    if not summary_parts:
        summary_parts.append(f"已进行{len(recent_history)}轮对话")

    summary = "；".join(summary_parts)

    # 截断到最大长度
    if len(summary) > max_length:
        summary = summary[:max_length] + "..."

    return summary


def enhance_transfer_context(current_agent_id: str, target_agent_id: str,
                            history: List[Dict[str, str]], question: str) -> str:
    """
    增强转接上下文，生成更智能的转接摘要

    参数:
        current_agent_id: 当前智能体ID
        target_agent_id: 目标智能体ID
        history: 对话历史
        question: 当前问题

    返回:
        增强的转接上下文
    """
    from config.agents import get_agent_config

    current_config = get_agent_config(current_agent_id)
    target_config = get_agent_config(target_agent_id)

    if not current_config or not target_config:
        return f"用户之前与{current_agent_id}对话，现在需要了解{target_agent_id}的相关信息。"

    current_city = current_config.get("city_name", "当前城市")
    target_city = target_config.get("city_name", "目标城市")

    # 生成对话摘要
    history_summary = summarize_dialogue_history(history)

    # 分析当前问题意图
    intent_keywords = []
    if "怎么去" in question or "路线" in question:
        intent_keywords.append("交通路线")
    if "门票" in question or "价格" in question:
        intent_keywords.append("门票价格")
    if "开放时间" in question or "时间" in question:
        intent_keywords.append("开放时间")
    if "美食" in question or "吃" in question:
        intent_keywords.append("美食推荐")
    if "住宿" in question or "住" in question:
        intent_keywords.append("住宿信息")

    intent_desc = f"关于{', '.join(intent_keywords)}" if intent_keywords else "旅游相关问题"

    # 构建增强的转接上下文
    enhanced_context = (
        f"【智能体转接上下文】\n"
        f"用户之前与{current_city}的{current_config.get('name', '导游')}对话，"
    )

    if history_summary:
        enhanced_context += f"讨论了：{history_summary}。\n"
    else:
        enhanced_context += "进行了一些交流。\n"

    enhanced_context += (
        f"现在用户{intent_desc}，需要转接到{target_city}的{target_config.get('name', '导游')}。\n"
        f"请基于这个背景，自然地衔接并回答用户的问题。"
    )

    return enhanced_context


def manage_dialogue_history(history: List[Dict[str, str]],
                           new_user_input: str,
                           new_assistant_response: str,
                           max_history_length: int = 10) -> List[Dict[str, str]]:
    """
    管理对话历史，实现智能窗口控制

    参数:
        history: 当前对话历史
        new_user_input: 新的用户输入
        new_assistant_response: 新的助手回复
        max_history_length: 最大历史长度

    返回:
        更新后的对话历史
    """
    # 添加新对话回合
    updated_history = history.copy()

    # 添加用户输入（如果有）
    if new_user_input and new_user_input.strip():
        updated_history.append({"role": "user", "content": new_user_input})

    # 添加助手回复（如果有）
    if new_assistant_response and new_assistant_response.strip():
        updated_history.append({"role": "assistant", "content": new_assistant_response})

    # 如果历史过长，进行智能截断（保留开头的重要上下文和最近的对话）
    if len(updated_history) > max_history_length:
        # 保留前2条（可能包含重要上下文）和最后(max_history_length-2)条
        important_context = updated_history[:2]
        recent_conversation = updated_history[-(max_history_length - 2):]
        updated_history = important_context + recent_conversation

    return updated_history


# ===================================================================