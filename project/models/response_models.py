from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class ChatRequest(BaseModel):
    """聊天请求模型"""
    question: str
    agent_id: str = "agent_beijing"
    use_search: bool = False  # 是否使用实时搜索
    latitude: Optional[float] = None  # 用户当前位置纬度
    longitude: Optional[float] = None  # 用户当前位置经度
    voice_input: Optional[bool] = False  # 是否为语音输入

class ChatResponse(BaseModel):
    """聊天响应模型"""
    reply: str
    context: str
    search_results: Optional[str] = None
    map_info: Optional[Dict[str, Any]] = None
    avatar_info: Dict[str, Any]
    voice_url: Optional[str] = None  # 语音合成URL
    suggestions: List[str] = []  # 推荐问题

class MapRequest(BaseModel):
    """地图请求模型"""
    agent_id: str
    query_type: str  # navigation, nearby, search
    destination: Optional[str] = None
    origin: Optional[str] = None
    keywords: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    radius: int = 5000  # 搜索半径（米）

class MapResponse(BaseModel):
    """地图响应模型"""
    status: str
    info: str
    data: Dict[str, Any]
    route_image: Optional[str] = None  # 路线图Base64

class VoiceRequest(BaseModel):
    """语音请求模型"""
    text: str
    agent_id: str
    speed: int = 5  # 语速 0-9
    pitch: int = 5  # 音调 0-9
    volume: int = 5  # 音量 0-9

class VoiceResponse(BaseModel):
    """语音响应模型"""
    audio_url: str
    duration: float  # 音频时长（秒）