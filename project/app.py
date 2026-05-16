"""
旅游智能体后端API服务器
提供智能体对话、景点攻略生成等核心功能
"""
import sys

# Python 3.14+ 与 SQLAlchemy v1 / Pydantic v1 不兼容
if sys.version_info >= (3, 14):
    print("=" * 60)
    print("错误: Python 3.14+ 与 SQLAlchemy v1 / Pydantic v1 不兼容")
    print("=" * 60)
    print("当前Python版本:", sys.version)
    print("\n解决方案:")
    print("1. 使用 Python 3.11 运行项目（推荐）")
    print("2. 创建 Python 3.11 虚拟环境后运行")
    print("=" * 60)
    sys.exit(1)

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, validator, Field
from typing import Optional, Dict, Any, List
import logging
import uvicorn

# 导入配置
try:
    from config.settings import settings, init_settings
    # 初始化配置
    init_settings()
except ImportError as e:
    print(f"导入配置模块失败: {e}")
    raise
except ValueError as e:
    print(f"配置验证失败: {e}")
    sys.exit(1)

# 导入认证模块
try:
    from config.auth import auth_middleware
except ImportError as e:
    print(f"导入认证模块失败: {e}")
    raise

# 导入安全模块
try:
    from config.security import security_middleware, get_cors_config
except ImportError as e:
    print(f"导入安全模块失败: {e}")
    raise

# 导入错误处理模块
try:
    from config.error_handler import setup_exception_handlers, APIException, ResourceNotFoundException
except ImportError as e:
    print(f"导入错误处理模块失败: {e}")
    raise

# 导入限流模块
try:
    from config.rate_limit import rate_limit_middleware
except ImportError as e:
    print(f"导入限流模块失败: {e}")
    raise

# 导入监控模块
try:
    from config.monitoring import monitoring_middleware, get_monitoring_stats
except ImportError as e:
    print(f"导入监控模块失败: {e}")
    raise

# 导入智能体核心功能
try:
    from agent_core import get_chat_response, enhance_transfer_context
    from config.agents import AGENT_ROSTER
    from services.region_service import region_service
    from services.voice_service import VoiceService
    from models.response_models import VoiceRequest, VoiceResponse
except ImportError as e:
    print(f"导入模块失败，请确保依赖已安装: {e}")
    print("请运行: pip install -r requirements.txt")
    raise

# 初始化语音服务
voice_service = VoiceService()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="旅游智能体API",
    description="提供城市数字人对话和智能旅游攻略服务",
    version="1.0.0"
)

# 配置CORS（使用安全模块中的配置）
cors_config = get_cors_config()
app.add_middleware(
    CORSMiddleware,
    **cors_config
)

# 配置静态文件服务（用于语音音频文件）
# 注意：voice_service.py 生成的音频文件保存在 ./audio_cache 目录
# 返回的URL路径为 /audio/{filename}.mp3
app.mount("/audio", StaticFiles(directory="audio_cache"), name="audio")

# 设置统一异常处理器
setup_exception_handlers(app)

# 添加限流中间件
app.middleware("http")(rate_limit_middleware)

# 添加监控中间件
app.middleware("http")(monitoring_middleware)


# 请求/响应模型
class ChatRequest(BaseModel):
    """智能体聊天请求"""
    question: str
    agent_id: str = "agent_beijing"
    use_search: bool = False
    user_location: Optional[Dict[str, float]] = None
    session_id: str = "default"
    transfer_context: Optional[str] = None  # 转接上下文（历史摘要）

    @validator('question')
    def validate_question_not_empty(cls, v):
        """验证问题不为空"""
        if not v or not v.strip():
            raise ValueError('问题不能为空')
        return v.strip()

    @validator('agent_id')
    def validate_agent_id_exists(cls, v):
        """验证智能体ID存在"""
        # 延迟导入以避免循环依赖
        try:
            from config.agents import AGENT_ROSTER
            if v not in AGENT_ROSTER:
                raise ValueError(f'智能体ID不存在: {v}')
        except ImportError:
            # 如果无法导入，跳过验证（开发阶段）
            pass
        return v

    @validator('user_location')
    def validate_user_location(cls, v):
        """验证用户位置格式"""
        if v is not None:
            if 'lat' not in v or 'lng' not in v:
                raise ValueError('用户位置必须包含lat和lng字段')
            if not (-90 <= v['lat'] <= 90):
                raise ValueError('纬度必须在-90到90之间')
            if not (-180 <= v['lng'] <= 180):
                raise ValueError('经度必须在-180到180之间')
        return v

class LLMChatRequest(BaseModel):
    """前端LLM接口请求（兼容旧格式）"""
    prompt: str
    question: str
    temperature: float = 0.7

class ChatResponse(BaseModel):
    """聊天响应"""
    success: bool
    reply: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    msg: Optional[str] = None
    suggestions: Optional[List[str]] = None
    # 转接相关字段
    transfer_suggested: bool = False  # 是否建议转接
    transfer_city: Optional[str] = None  # 建议转接的城市
    transfer_agent_id: Optional[str] = None  # 建议转接的智能体ID
    transfer_message: Optional[str] = None  # 转接建议话术

class TransferRequest(BaseModel):
    """智能体转接请求"""
    from_agent_id: str  # 当前智能体ID
    to_agent_id: str  # 目标智能体ID
    session_id: str  # 会话ID（保持不变）
    question: str  # 用户问题（可重新回答）
    transfer_context: Optional[str] = None  # 转接上下文

class LLMChatResponse(BaseModel):
    """前端LLM接口响应"""
    success: bool
    data: Optional[str] = None
    msg: Optional[str] = None

# API端点
@app.get("/")
async def root():
    """根端点（API文档）"""

    return {
        "service": "旅游智能体API",
        "version": "1.0.0",
        "description": "提供城市数字人对话和智能旅游攻略服务",
        "environment": settings.app_env,
        "endpoints": {
            "健康检查": {"path": "/health", "method": "GET", "auth_required": False},
            "智能体列表": {"path": "/agents", "method": "GET", "auth_required": False},
            "城市列表": {"path": "/api/cities", "method": "GET", "auth_required": False},
            "智能体对话": {"path": "/chat", "method": "POST", "auth_required": False},
            "智能体转接": {"path": "/transfer", "method": "POST", "auth_required": False},
            "前端LLM接口": {"path": "/api/llm/chat", "method": "POST", "auth_required": False},
            "API文档": {"path": "/docs", "method": "GET", "auth_required": False},
            "交互式文档": {"path": "/redoc", "method": "GET", "auth_required": False}
        },
        "documentation": {
            "openapi": "/openapi.json",
            "swagger_ui": "/docs",
            "redoc": "/redoc"
        },
        "configuration": {
            "deepseek_llm": bool(settings.deepseek_api_key.get_secret_value()),
            "amap_api": bool(settings.amap_api_key.get_secret_value()),
            "baidu_tts": bool(settings.baidu_tts_api_key and settings.baidu_tts_api_key.get_secret_value()),
            "cors_allowed_origins": settings.get_allowed_origins()[:3]  # 只显示前3个
        }
    }

@app.get("/health")
async def health_check():
    """健康检查端点（返回系统状态和配置信息）"""
    from datetime import datetime
    import socket

    # 获取主机名
    hostname = socket.gethostname()

    # 检查基本配置
    config_status = {
        "deepseek_api": bool(settings.deepseek_api_key.get_secret_value()),
        "amap_api": bool(settings.amap_api_key.get_secret_value()),
        "baidu_tts": bool(settings.baidu_tts_api_key and settings.baidu_tts_api_key.get_secret_value()),
        "baidu_search": bool(settings.baidu_api_key and settings.baidu_api_key.get_secret_value()),
        "redis": bool(settings.redis_host),
    }

    # 确定总体状态
    all_essential = config_status["deepseek_api"] and config_status["amap_api"]
    status_level = "healthy" if all_essential else "degraded"

    return {
        "status": status_level,
        "service": "旅游智能体API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "environment": settings.app_env,
        "hostname": hostname,
        "config": config_status,
        "endpoints": {
            "agents": "/agents",
            "chat": "/chat (POST)",
            "transfer": "/transfer (POST)",
            "llm_chat": "/api/llm/chat (POST)",
            "cities": "/api/cities"
        },
    }

@app.get("/agents")
async def get_agents():
    """获取所有可用智能体（用于test_api.py）"""
    try:
        agents = []
        for agent_id, config in AGENT_ROSTER.items():
            agents.append({
                "agent_id": agent_id,
                "city": config["city"],
                "city_name": config["city_name"],
                "name": config["name"],
                "role": config["role"],
                "greeting": config.get("greeting", ""),
                "specialties": config.get("specialties", [])
            })

        return {
            "success": True,
            "agents": agents,
            "count": len(agents)
        }
    except Exception as e:
        logger.error(f"获取智能体列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取智能体列表失败")

@app.post("/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """智能体对话接口（支持转接建议）"""
    try:
        logger.info(f"收到对话请求: agent_id={request.agent_id}, question={request.question[:50]}...")

        # 1. 检查是否需要转接（排除已经包含transfer_context的情况）
        if not request.transfer_context:  # 如果是正常对话，不是转接后的对话
            need_transfer, transfer_city, transfer_agent_id = region_service.should_transfer(
                current_agent_id=request.agent_id,
                question=request.question
            )

            if need_transfer and transfer_city and transfer_agent_id:
                # 生成转接建议话术
                transfer_message = region_service.get_transfer_suggestion(
                    current_agent_id=request.agent_id,
                    target_city=transfer_city,
                    target_agent_id=transfer_agent_id
                )

                logger.info(f"建议转接: {request.agent_id} -> {transfer_agent_id} (城市: {transfer_city})")

                return ChatResponse(
                    success=True,
                    reply=transfer_message,
                    transfer_suggested=True,
                    transfer_city=transfer_city,
                    transfer_agent_id=transfer_agent_id,
                    transfer_message=transfer_message,
                    data={},  # 空数据，因为只是建议
                    suggestions=[]  # 转接时不提供推荐问题
                )

        # 2. 正常对话或转接后的对话
        # 调用智能体核心，传递转接上下文（如果有）
        result = get_chat_response(
            user_input=request.question,
            agent_id=request.agent_id,
            use_search=request.use_search,
            user_location=request.user_location,
            session_id=request.session_id,
            transfer_context=request.transfer_context  # 新增参数
        )

        return ChatResponse(
            success=True,
            reply=result.get("reply", ""),
            data={
                "context": result.get("context", ""),
                "search_results": result.get("search_results", ""),
                "map_info": result.get("map_info", ""),
                "avatar_info": result.get("avatar_info", {}),
                "voice_url": result.get("voice_url"),
            },
            suggestions=result.get("suggestions", []),
            # 转接相关字段设为False/None
            transfer_suggested=False,
            transfer_city=None,
            transfer_agent_id=None,
            transfer_message=None
        )

    except Exception as e:
        logger.error(f"智能体对话失败: {e}")
        return ChatResponse(
            success=False,
            msg=f"对话失败: {str(e)}",
            transfer_suggested=False,
            transfer_city=None,
            transfer_agent_id=None,
            transfer_message=None
        )

@app.post("/transfer", response_model=ChatResponse)
async def transfer_agent(request: TransferRequest):
    """智能体转接接口"""
    try:
        logger.info(f"收到转接请求: {request.from_agent_id} -> {request.to_agent_id}, session={request.session_id}")

        # 验证智能体是否存在
        if request.from_agent_id not in AGENT_ROSTER:
            raise HTTPException(status_code=400, detail=f"源智能体不存在: {request.from_agent_id}")
        if request.to_agent_id not in AGENT_ROSTER:
            raise HTTPException(status_code=400, detail=f"目标智能体不存在: {request.to_agent_id}")

        # 构建转接上下文（使用增强的上下文生成）
        if request.transfer_context:
            transfer_context = request.transfer_context
        else:
            # 使用增强的转接上下文生成
            # 注意：这里没有对话历史，所以传递空列表
            # 在实际应用中，应从会话存储中获取历史
            transfer_context = enhance_transfer_context(
                current_agent_id=request.from_agent_id,
                target_agent_id=request.to_agent_id,
                history=[],  # 暂时为空，后续可扩展
                question=request.question
            )

        # 调用目标智能体，传递转接上下文
        result = get_chat_response(
            user_input=request.question,
            agent_id=request.to_agent_id,
            use_search=True,  # 转接后默认使用搜索获取最新信息
            user_location=None,
            session_id=request.session_id,  # 保持相同会话ID
            transfer_context=transfer_context
        )

        # 获取目标智能体的欢迎语
        target_config = AGENT_ROSTER.get(request.to_agent_id, {})
        greeting = target_config.get("greeting", f"您好，我是{target_config.get('name', '导游')}！")

        # 组合欢迎语和回答
        full_reply = f"{greeting}\n\n{result.get('reply', '')}"

        return ChatResponse(
            success=True,
            reply=full_reply,
            data={
                "context": result.get("context", ""),
                "search_results": result.get("search_results", ""),
                "map_info": result.get("map_info", ""),
                "avatar_info": result.get("avatar_info", {}),
                "voice_url": result.get("voice_url"),
            },
            suggestions=result.get("suggestions", []),
            # 转接相关字段设为False/None
            transfer_suggested=False,
            transfer_city=None,
            transfer_agent_id=None,
            transfer_message=None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"智能体转接失败: {e}")
        return ChatResponse(
            success=False,
            msg=f"转接失败: {str(e)}",
            transfer_suggested=False,
            transfer_city=None,
            transfer_agent_id=None,
            transfer_message=None
        )

@app.post("/api/voice/synthesize", response_model=VoiceResponse)
async def synthesize_voice(request: VoiceRequest):
    """
    语音合成接口
    将文本转换为语音，支持不同智能体风格
    """
    try:
        logger.info(f"收到语音合成请求: agent_id={request.agent_id}, text_length={len(request.text)}")

        # 调用语音服务
        audio_url = await voice_service.text_to_speech(
            text=request.text,
            agent_id=request.agent_id,
            speed=request.speed,
            pitch=request.pitch,
            volume=request.volume,
            person=0  # 默认使用女声，语音服务内部会根据agent_id调整
        )

        if not audio_url:
            raise HTTPException(status_code=500, detail="语音合成失败，请检查TTS服务配置")

        # 返回音频URL（前端通过/audio/路径访问）
        # 注意：语音服务返回的URL已经包含/audio/前缀
        return VoiceResponse(
            audio_url=audio_url,
            duration=0.0  # 暂时不计算时长，可后续扩展
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"语音合成异常: {e}")
        raise HTTPException(status_code=500, detail=f"语音合成异常: {str(e)}")

@app.post("/api/llm/chat", response_model=LLMChatResponse)
async def llm_chat(request: LLMChatRequest):
    """
    前端LLM接口（兼容common.js）
    根据前端传参生成旅游攻略
    """
    try:
        logger.info(f"收到LLM请求: question={request.question[:50]}...")

        # 从前端的prompt中提取景点名称
        # 前端格式: "请生成{景点名}的详细旅游攻略"
        import re
        spot_match = re.search(r'生成(.+?)的详细旅游攻略', request.question)
        if spot_match:
            spot_name = spot_match.group(1).strip()
        else:
            # 尝试从prompt中提取
            spot_match = re.search(r'生成(.+?)的旅游攻略', request.prompt)
            spot_name = spot_match.group(1).strip() if spot_match else "未知景点"

        logger.info(f"提取到景点名称: {spot_name}")

        # 根据景点名称选择智能体（简单映射）
        city_to_agent = {
            "北京": "agent_beijing",
            "故宫": "agent_beijing",
            "西安": "agent_xian",
            "兵马俑": "agent_xian",
            "杭州": "agent_hangzhou",
            "西湖": "agent_hangzhou",
            "成都": "agent_chengdu",
            "熊猫": "agent_chengdu",
            "广州": "agent_guangzhou",
            "上海": "agent_shanghai"
        }

        # 查找匹配的智能体
        agent_id = "agent_beijing"  # 默认
        for keyword, agent in city_to_agent.items():
            if keyword in spot_name:
                agent_id = agent
                break

        # 构建问题
        question = f"请为我详细介绍一下{spot_name}，包括游玩路线、门票信息、交通方式和周边美食。"

        # 调用智能体
        result = get_chat_response(
            user_input=question,
            agent_id=agent_id,
            use_search=True,  # 攻略生成使用实时搜索
            session_id=f"strategy_{spot_name}"
        )

        # 返回格式兼容前端
        return LLMChatResponse(
            success=True,
            data=result.get("reply", "抱歉，暂时无法生成攻略。")
        )

    except Exception as e:
        logger.error(f"LLM聊天失败: {e}")
        # 降级方案：返回简单提示
        return LLMChatResponse(
            success=False,
            msg="AI服务暂时不可用",
            data="抱歉，AI服务暂时不可用，请稍后再试或联系管理员。"
        )

@app.get("/api/cities")
async def get_city_list():
    """获取城市列表（用于前端下拉选择）"""
    try:
        cities = []
        for agent_id, config in AGENT_ROSTER.items():
            cities.append({
                "id": agent_id,
                "name": config["city_name"],
                "value": config["city"],
                "agent_name": config["name"]
            })

        return {
            "success": True,
            "cities": cities
        }
    except Exception as e:
        logger.error(f"获取城市列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取城市列表失败")

# 导入红色景点数据模块
try:
    from red_spots_data import load_red_spots, get_spot_by_id, generate_guide_template, generate_lesson_plan_template
except ImportError as e:
    print(f"导入红色景点数据模块失败: {e}")
    raise


@app.get("/api/red-spots")
async def get_red_spots():
    """获取所有宁波红色景点列表"""
    try:
        spots = load_red_spots()
        # 返回精简列表（不含完整历史文本，减少数据量）
        spot_list = []
        for spot in spots:
            spot_list.append({
                "id": spot.get("id"),
                "name": spot.get("name"),
                "address": spot.get("address"),
                "district": spot.get("district"),
                "category": spot.get("category"),
                "opening_hours": spot.get("opening_hours"),
                "ticket_price": spot.get("ticket_price"),
                "keywords": spot.get("keywords", []),
                "lat": spot.get("lat"),
                "lng": spot.get("lng"),
            })

        return {
            "success": True,
            "count": len(spot_list),
            "spots": spot_list
        }
    except Exception as e:
        logger.error(f"获取红色景点列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取红色景点列表失败")


@app.get("/api/red-spots/{spot_id}")
async def get_red_spot_detail(spot_id: str):
    """获取单个红色景点详情"""
    try:
        spot = get_spot_by_id(spot_id)
        if not spot:
            raise HTTPException(status_code=404, detail=f"未找到景点: {spot_id}")

        return {
            "success": True,
            "spot": spot
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取红色景点详情失败: {e}")
        raise HTTPException(status_code=500, detail="获取红色景点详情失败")


class RedSpotGenerateRequest(BaseModel):
    """红色景点内容生成请求"""
    spot_id: str
    type: str  # "guide" 或 "lesson_plan"
    session_id: Optional[str] = None

    @validator('type')
    def validate_type(cls, v):
        """验证生成类型"""
        if v not in ("guide", "lesson_plan"):
            raise ValueError('type必须是"guide"或"lesson_plan"')
        return v


@app.post("/api/red-spots/generate")
async def generate_red_spot_content(request: RedSpotGenerateRequest):
    """
    生成游玩攻略或课堂教案
    优先调用LLM生成，如果LLM不可用则返回基于数据的模板化内容
    """
    try:
        # 1. 获取景点数据
        spot = get_spot_by_id(request.spot_id)
        if not spot:
            raise HTTPException(status_code=404, detail=f"未找到景点: {request.spot_id}")

        spot_name = spot.get("name", "未知景点")
        generate_type = "游玩攻略" if request.type == "guide" else "课堂教案"

        logger.info(f"收到红色景点内容生成请求: spot={spot_name}, type={generate_type}")

        # 2. 尝试调用LLM生成
        llm_success = False
        llm_content = None

        try:
            if request.type == "guide":
                prompt = (
                    f"请为以下宁波红色景点生成一份详细的游玩攻略，"
                    f"包括基本信息、交通指南、游览建议、注意事项和周边推荐等。\n\n"
                    f"景点名称：{spot_name}\n"
                    f"景点类别：{spot.get('category', '')}\n"
                    f"地址：{spot.get('address', '')}\n"
                    f"开放时间：{spot.get('opening_hours', '')}\n"
                    f"门票价格：{spot.get('ticket_price', '')}\n"
                    f"交通方式：{spot.get('traffic', '')}\n"
                    f"历史简介：{spot.get('history', '')}\n"
                    f"关键词：{', '.join(spot.get('keywords', []))}\n\n"
                    f"请用Markdown格式输出，内容详实、结构清晰。"
                )
            else:
                prompt = (
                    f"请为以下宁波红色景点生成一份课堂教案，"
                    f"适用于初中/高中红色教育课程。\n\n"
                    f"景点名称：{spot_name}\n"
                    f"景点类别：{spot.get('category', '')}\n"
                    f"所在区域：宁波市{spot.get('district', '')}\n"
                    f"历史简介：{spot.get('history', '')}\n"
                    f"关键词：{', '.join(spot.get('keywords', []))}\n\n"
                    f"教案应包含：教学目标（知识与技能、过程与方法、情感态度与价值观）、"
                    f"教学重点与难点、教学过程（导入、讲授、探究、总结）、课后作业和教学反思等部分。\n"
                    f"请用Markdown格式输出。"
                )

            result = get_chat_response(
                user_input=prompt,
                agent_id="agent_beijing",  # 使用默认智能体
                use_search=False,
                session_id=request.session_id or f"red_spot_{request.spot_id}_{request.type}"
            )

            llm_content = result.get("reply", "")
            if llm_content and len(llm_content) > 50:
                llm_success = True
                logger.info(f"LLM生成{generate_type}成功，内容长度: {len(llm_content)}")

        except Exception as e:
            logger.warning(f"LLM生成失败，使用模板降级方案: {e}")

        # 3. 根据LLM结果选择输出
        if llm_success and llm_content:
            content = llm_content
            source = "llm"
        else:
            # 降级方案：使用模板生成
            logger.info(f"使用模板生成{generate_type}（降级方案）")
            if request.type == "guide":
                content = generate_guide_template(spot)
            else:
                content = generate_lesson_plan_template(spot)
            source = "template"

        return {
            "success": True,
            "spot_id": request.spot_id,
            "spot_name": spot_name,
            "type": request.type,
            "type_label": generate_type,
            "source": source,
            "content": content
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"生成红色景点内容失败: {e}")
        raise HTTPException(status_code=500, detail=f"生成内容失败: {str(e)}")


if __name__ == "__main__":
    """启动服务器"""
    logger.info("=" * 60)
    logger.info(f"启动旅游智能体API服务器 - 环境: {settings.app_env}")
    logger.info(f"应用名称: {settings.app_name}")
    logger.info(f"调试模式: {settings.debug}")

    # 显示配置状态
    logger.info("-" * 40)
    logger.info("配置状态:")
    logger.info(f"  DeepSeek API: {'[OK] 已配置' if settings.deepseek_api_key.get_secret_value() else '[FAIL] 未配置'}")
    logger.info(f"  高德地图 API: {'[OK] 已配置' if settings.amap_api_key.get_secret_value() else '[FAIL] 未配置'}")
    logger.info(f"  百度TTS API: {'[OK] 已配置' if settings.baidu_tts_api_key else '[WARN] 未配置'}")
    logger.info(f"  API密钥: {'[OK] 已配置' if settings.api_key.get_secret_value() else '[WARN] 未配置'}")

    # CORS配置
    cors_origins = settings.get_allowed_origins()
    logger.info(f"  CORS允许源: {cors_origins[:3]}{'...' if len(cors_origins) > 3 else ''}")

    logger.info("-" * 40)
    logger.info("服务信息:")
    logger.info(f"  接口文档: http://localhost:8080/docs")
    logger.info(f"  健康检查: http://localhost:8080/health")
    logger.info(f"  服务地址: http://0.0.0.0:8080")
    logger.info("=" * 60)

    uvicorn.run(
        "app:app",
        host="0.0.0.0",  # 允许所有网络接口访问
        port=8080,        # 统一使用8080端口
        reload=False       # 开发模式热重载,这个项目一直保持关闭就行
    )