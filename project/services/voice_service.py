import aiohttp
import asyncio
import base64
import hashlib
import json
import os
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from pathlib import Path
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


class VoiceService:
    """语音合成服务（支持百度TTS）"""

    def __init__(self):
        self.api_key = settings.baidu_tts_api_key.get_secret_value() if settings.baidu_tts_api_key else None
        self.secret_key = settings.baidu_tts_secret_key.get_secret_value() if settings.baidu_tts_secret_key else ''
        self.access_token = None
        self.token_expire_time = None
        self.audio_cache_dir = Path("audio_cache")
        self.audio_cache_dir.mkdir(exist_ok=True)

        if not self.api_key:
            logger.warning("BAIDU_TTS_API_KEY 未配置，语音合成功能将不可用")

        # 清理旧缓存（保留7天）
        self._clean_old_cache(days=7)

    async def get_access_token(self, max_retries: int = 3):
        """获取百度TTS访问令牌，支持重试机制"""
        # 检查现有令牌是否有效
        if self.access_token and self.token_expire_time and self.token_expire_time > datetime.now():
            logger.debug("使用现有访问令牌")
            return self.access_token

        # 检查API密钥配置
        if not self.api_key or not self.secret_key:
            logger.error("百度TTS API密钥或Secret密钥未配置")
            return None

        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key
        }

        last_exception = None
        for attempt in range(max_retries):
            try:
                logger.debug(f"获取访问令牌尝试 {attempt + 1}/{max_retries}")
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, params=params, timeout=10) as response:
                        if response.status != 200:
                            error_text = await response.text()
                            logger.error(f"获取令牌失败，状态码: {response.status}, 错误: {error_text}")
                            last_exception = Exception(f"HTTP {response.status}: {error_text}")
                            continue

                        data = await response.json()

                        if "error" in data:
                            error_msg = data.get("error_description", data.get("error", "未知错误"))
                            logger.error(f"百度API返回错误: {error_msg}")
                            last_exception = Exception(f"百度API错误: {error_msg}")
                            continue

                        self.access_token = data.get("access_token")
                        expires_in = data.get("expires_in", 2592000)  # 默认30天
                        self.token_expire_time = datetime.now() + timedelta(seconds=expires_in - 3600)

                        if self.access_token:
                            logger.info(f"访问令牌获取成功，有效期至: {self.token_expire_time}")
                            return self.access_token
                        else:
                            logger.error("响应中未找到access_token字段")
                            last_exception = Exception("响应中缺少access_token字段")

            except asyncio.TimeoutError:
                logger.warning(f"获取令牌超时 (尝试 {attempt + 1}/{max_retries})")
                last_exception = asyncio.TimeoutError("请求超时")
            except aiohttp.ClientError as e:
                logger.warning(f"网络连接错误 (尝试 {attempt + 1}/{max_retries}): {e}")
                last_exception = e
            except Exception as e:
                logger.error(f"获取令牌时发生未知错误 (尝试 {attempt + 1}/{max_retries}): {e}")
                last_exception = e

            # 指数退避（除了最后一次尝试）
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 1, 2, 4秒
                logger.debug(f"等待 {wait_time} 秒后重试...")
                await asyncio.sleep(wait_time)

        logger.error(f"获取访问令牌失败，已重试 {max_retries} 次")
        return None

    def _get_cache_key(self, text: str, agent_id: str, speed: int, pitch: int) -> str:
        """生成缓存key"""
        content = f"{text}_{agent_id}_{speed}_{pitch}"
        return hashlib.md5(content.encode()).hexdigest()

    def _get_cache_path(self, cache_key: str) -> Path:
        """获取缓存文件路径"""
        return self.audio_cache_dir / f"{cache_key}.mp3"

    def _clean_old_cache(self, days: int = 7):
        """清理过期缓存"""
        try:
            cutoff = datetime.now() - timedelta(days=days)
            for cache_file in self.audio_cache_dir.glob("*.mp3"):
                mtime = datetime.fromtimestamp(cache_file.stat().st_mtime)
                if mtime < cutoff:
                    cache_file.unlink()
                    logger.debug(f"清理过期缓存: {cache_file}")
        except Exception as e:
            logger.error(f"清理缓存失败: {e}")

    def _detect_content_emotion(self, text: str) -> Dict[str, int]:
        """检测文本内容的情感倾向，调整语音参数"""
        # 默认参数
        adjustments = {
            'speed': 5,  # 语速 0-9 (慢-快)
            'pitch': 5,  # 音调 0-9 (低-高)
            'volume': 5, # 音量 0-9 (小-大)
            'person_adjust': 0  # 人员类型微调
        }

        text_lower = text.lower()

        # 历史/文化内容 -> 较慢语速，较低音调，更庄重
        history_keywords = ['历史', '文化', '故事', '传说', '由来', '背景', '古', '朝代', '皇帝', '文物']
        if any(kw in text_lower for kw in history_keywords):
            adjustments['speed'] = 4  # 稍慢
            adjustments['pitch'] = 4  # 稍低音调
            adjustments['person_adjust'] = 1  # 更正式的声音

        # 美食/娱乐内容 -> 较快语速，较高音调，更活泼
        food_entertainment_keywords = ['美食', '小吃', '好吃', '餐厅', '饭店', '娱乐', '好玩', '有趣', '精彩', '推荐']
        if any(kw in text_lower for kw in food_entertainment_keywords):
            adjustments['speed'] = 6  # 稍快
            adjustments['pitch'] = 6  # 稍高音调
            adjustments['person_adjust'] = 0  # 保持原有

        # 交通/路线内容 -> 中等语速，清晰发音
        transport_keywords = ['交通', '路线', '怎么去', '怎么走', '导航', '公交', '地铁', '自驾', '距离', '时间']
        if any(kw in text_lower for kw in transport_keywords):
            adjustments['speed'] = 5  # 中等
            adjustments['pitch'] = 5  # 中等
            adjustments['person_adjust'] = 0  # 保持原有

        # 紧急/重要信息 -> 较慢语速，较高音量
        important_keywords = ['注意', '小心', '重要', '必须', '紧急', '危险', '警告', '禁止']
        if any(kw in text_lower for kw in important_keywords):
            adjustments['speed'] = 4  # 较慢以便听清
            adjustments['volume'] = 7  # 较高音量
            adjustments['person_adjust'] = 1  # 更正式

        # 问候/友好内容 -> 中等语速，适中音调
        greeting_keywords = ['您好', '欢迎', '谢谢', '再见', '祝您', '愉快', '开心']
        if any(kw in text_lower for kw in greeting_keywords):
            adjustments['speed'] = 5
            adjustments['pitch'] = 6  # 稍高音调显得友好
            adjustments['person_adjust'] = 0

        logger.debug(f"内容情感检测: 文本长度={len(text)}, 调整参数={adjustments}")
        return adjustments

    async def text_to_speech(self, text: str, agent_id: str,
                             speed: int = 5, pitch: int = 5,
                             volume: int = 5, person: int = 0) -> Optional[str]:
        """
        文本转语音

        参数:
            text: 要合成的文本
            agent_id: 智能体ID（用于风格匹配）
            speed: 语速 0-9
            pitch: 音调 0-9
            volume: 音量 0-9
            person: 发音人 0=普通女声,1=普通男声,3=情感男声,4=情感儿童,5=情感女声

        返回:
            音频文件的URL路径
        """
        try:
            # 参数验证
            if not text or not text.strip():
                logger.error("文本内容不能为空")
                return None

            text = text.strip()
            if len(text) > 1024:  # 百度TTS限制
                logger.warning(f"文本过长({len(text)}字符)，将截断前1024字符")
                text = text[:1024]

            # 验证参数范围
            if not (0 <= speed <= 9):
                logger.warning(f"语速参数{speed}超出范围0-9，使用默认值5")
                speed = 5
            if not (0 <= pitch <= 9):
                logger.warning(f"音调参数{pitch}超出范围0-9，使用默认值5")
                pitch = 5
            if not (0 <= volume <= 9):
                logger.warning(f"音量参数{volume}超出范围0-9，使用默认值5")
                volume = 5
            if person not in [0, 1, 3, 4, 5]:
                logger.warning(f"发音人参数{person}无效，使用默认值0")
                person = 0

            # 检查缓存
            cache_key = self._get_cache_key(text, agent_id, speed, pitch)
            cache_path = self._get_cache_path(cache_key)

            if cache_path.exists():
                # 缓存命中
                cache_age = datetime.now() - datetime.fromtimestamp(cache_path.stat().st_mtime)
                if cache_age.days < 7:  # 7天内有效
                    return f"/audio/{cache_key}.mp3"

            # 获取访问令牌
            token = await self.get_access_token()
            if not token:
                logger.error("无法获取TTS访问令牌")
                return None

            # 百度TTS API
            url = "https://tsn.baidu.com/text2audio"

            # 根据agent_id调整语音参数
            if "beijing" in agent_id:
                person = 1  # 北京用男声
            elif "hangzhou" in agent_id:
                person = 0  # 杭州用女声
            elif "xian" in agent_id:
                person = 3  # 西安用情感男声
            elif "chengdu" in agent_id:
                person = 4  # 成都用情感儿童
            else:
                person = 5  # 默认情感女声

            # 基于内容情感调整语音参数
            emotion_adjustments = self._detect_content_emotion(text)

            # 应用情感调整（在基础参数上微调）
            adjusted_speed = max(0, min(9, speed + (emotion_adjustments['speed'] - 5)))
            adjusted_pitch = max(0, min(9, pitch + (emotion_adjustments['pitch'] - 5)))
            adjusted_volume = max(0, min(9, volume + (emotion_adjustments['volume'] - 5)))

            # 微调person类型（如果有需要）
            if emotion_adjustments['person_adjust'] == 1 and person in [0, 1, 3, 4, 5]:
                # 向更正式的声音调整
                if person == 4:  # 情感儿童 -> 情感女声
                    person = 5
                elif person == 0:  # 普通女声 -> 情感女声
                    person = 5
                elif person == 1:  # 普通男声 -> 情感男声
                    person = 3

            logger.debug(f"语音参数: 基础(speed={speed}, pitch={pitch}, volume={volume}, person={person}) -> "
                        f"调整后(speed={adjusted_speed}, pitch={adjusted_pitch}, volume={adjusted_volume}, person={person})")

            # 构建请求参数
            data = {
                "tex": text,
                "tok": token,
                "cuid": "city_digital_human",
                "ctp": 1,
                "lan": "zh",
                "spd": adjusted_speed,
                "pit": adjusted_pitch,
                "vol": adjusted_volume,
                "per": person,
                "aue": 3  # MP3格式
            }

            async with aiohttp.ClientSession() as session:
                try:
                    async with session.post(url, data=data, timeout=30) as response:
                        if response.status == 200:
                            content_type = response.headers.get("Content-Type", "")

                            if "audio" in content_type:
                                # 成功返回音频
                                audio_data = await response.read()

                                # 保存到缓存
                                with open(cache_path, "wb") as f:
                                    f.write(audio_data)

                                logger.info(f"语音合成成功: 文本长度={len(text)}, 音频大小={len(audio_data)}字节, 缓存键={cache_key}")
                                return f"/audio/{cache_key}.mp3"
                            else:
                                # 返回的是错误信息
                                error_data = await response.text()
                                logger.error(f"TTS合成失败，服务器返回错误: {error_data}")
                                # 尝试解析JSON错误信息
                                try:
                                    error_json = json.loads(error_data)
                                    logger.error(f"百度TTS错误详情: {error_json}")
                                except:
                                    pass
                                return None
                        else:
                            error_data = await response.text()
                            logger.error(f"TTS请求失败，状态码: {response.status}, 错误: {error_data}")
                            return None
                except asyncio.TimeoutError:
                    logger.error("TTS请求超时，请检查网络连接或百度TTS服务状态")
                    return None
                except aiohttp.ClientError as e:
                    logger.error(f"TTS请求网络错误: {e}")
                    return None

        except Exception as e:
            logger.error(f"TTS合成异常: {e}")
            return None

    async def text_to_speech_stream(self, text: str, agent_id: str) -> Optional[bytes]:
        """流式TTS（直接返回音频数据）"""
        try:
            token = await self.get_access_token()
            if not token:
                return None

            url = "https://tsn.baidu.com/text2audio"

            # 简化参数，使用默认值
            data = {
                "tex": text,
                "tok": token,
                "cuid": "city_digital_human",
                "ctp": 1,
                "lan": "zh",
                "spd": 5,
                "pit": 5,
                "vol": 5,
                "per": 0,
                "aue": 3
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=data) as response:
                    if response.status == 200 and "audio" in response.headers.get("Content-Type", ""):
                        return await response.read()
                    else:
                        return None

        except Exception as e:
            logger.error(f"流式TTS异常: {e}")
            return None

    def get_voice_style_prompt(self, text: str, style: str) -> str:
        """根据角色风格添加语音标记"""

        # 简单规则：根据文本长度和标点添加标记
        if len(text) < 20:
            # 短句快速
            return f"[FAST]{text}"

        # 根据角色风格
        if "豪迈" in style or "秦腔" in style:
            # 豪迈风格：开头慢速强调
            parts = text.split("。", 1)
            if len(parts) > 1:
                return f"[SLOW]{parts[0]}。[NORMAL]{parts[1]}"

        elif "温婉" in style or "古风" in style:
            # 温婉风格：整体慢速
            return f"[SLOW]{text}"

        elif "活泼" in style:
            # 活泼风格：快速
            return f"[FAST]{text}"

        return text

    async def check_health(self) -> Dict[str, Any]:
        """
        检查语音服务健康状态
        返回包含服务状态、配置和连接信息的字典
        """

        health_info = {
            "service": "百度TTS语音合成",
            "timestamp": datetime.now().isoformat(),
            "config": {
                "api_key_configured": bool(self.api_key),
                "secret_key_configured": bool(self.secret_key),
                "audio_cache_dir": str(self.audio_cache_dir),
                "cache_dir_exists": self.audio_cache_dir.exists(),
            },
            "status": {
                "access_token_valid": False,
                "api_connection": False,
                "cache_writable": False,
            },
            "details": {}
        }

        # 检查缓存目录可写性
        try:
            test_file = self.audio_cache_dir / ".health_check"
            test_file.write_text("test")
            test_file.unlink()
            health_info["status"]["cache_writable"] = True
        except Exception as e:
            health_info["details"]["cache_error"] = str(e)

        # 检查访问令牌
        if self.api_key and self.secret_key:
            try:
                token = await self.get_access_token(max_retries=1)
                if token:
                    health_info["status"]["access_token_valid"] = True
                    health_info["details"]["token_expire_time"] = self.token_expire_time.isoformat() if self.token_expire_time else None
                else:
                    health_info["details"]["token_error"] = "无法获取访问令牌"
            except Exception as e:
                health_info["details"]["token_exception"] = str(e)
        else:
            health_info["details"]["config_error"] = "API密钥或Secret密钥未配置"

        # 测试API连接（简单TTS请求）
        if health_info["status"]["access_token_valid"]:
            try:
                # 使用短文本测试
                test_text = "测试"
                test_url = "https://tsn.baidu.com/text2audio"
                token = await self.get_access_token(max_retries=1)

                if token:
                    test_data = {
                        "tex": test_text,
                        "tok": token,
                        "cuid": "health_check",
                        "ctp": 1,
                        "lan": "zh",
                        "spd": 5,
                        "pit": 5,
                        "vol": 5,
                        "per": 0,
                        "aue": 3
                    }

                    async with aiohttp.ClientSession() as session:
                        async with session.post(test_url, data=test_data, timeout=10) as response:
                            health_info["status"]["api_connection"] = response.status == 200
                            health_info["details"]["api_response_status"] = response.status
                            if response.status != 200:
                                health_info["details"]["api_error"] = await response.text()
            except Exception as e:
                health_info["details"]["api_exception"] = str(e)

        # 总体健康状态
        health_info["healthy"] = (
            health_info["config"]["api_key_configured"] and
            health_info["status"]["access_token_valid"] and
            health_info["status"]["api_connection"]
        )

        return health_info
# Auto-generated: services/voice_service.py
