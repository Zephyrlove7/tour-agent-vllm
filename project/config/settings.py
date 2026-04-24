"""
配置管理模块
使用pydantic-settings管理环境变量配置
"""

import os
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator, SecretStr


class Settings(BaseSettings):
    """应用配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # 忽略未定义的额外环境变量
    )

    # ==================== 应用基本配置 ====================
    app_name: str = "旅游智能体系统"
    app_env: str = Field(default="development", description="运行环境: development, testing, production")
    debug: bool = Field(default=False, description="调试模式")

    # 应用密钥，用于JWT签名等
    secret_key: SecretStr = Field(default="", description="应用密钥，用于加密和签名")

    # API认证密钥（简易认证）
    api_key: SecretStr = Field(default="", description="API客户端认证密钥")


    # CORS配置
    allowed_origins: List[str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"],
        description="允许的CORS源"
    )

    # ==================== 数据库配置 ====================
    # 数据库连接字符串（或拆分各部分）
    database_url: SecretStr = Field(
        default="mysql+pymysql://root:@localhost:3306/tour?charset=utf8mb4",
        description="数据库连接字符串"
    )

    # 或拆分配置（二选一）
    mysql_host: str = Field(default="localhost", description="MySQL主机")
    mysql_port: int = Field(default=3306, description="MySQL端口")
    mysql_user: str = Field(default="root", description="MySQL用户名")
    mysql_password: SecretStr = Field(default="", description="MySQL密码")
    mysql_database: str = Field(default="tour", description="MySQL数据库名")

    # 数据库连接池配置
    db_pool_size: int = Field(default=10, description="数据库连接池大小")
    db_max_overflow: int = Field(default=20, description="最大溢出连接数")
    db_pool_recycle: int = Field(default=3600, description="连接回收时间（秒）")

    # ==================== AI服务配置 ====================
    # DeepSeek LLM
    deepseek_api_key: SecretStr = Field(default="", description="DeepSeek API密钥")
    deepseek_api_base: str = Field(default="https://api.deepseek.com", description="DeepSeek API基础URL")
    deepseek_model: str = Field(default="deepseek-chat", description="DeepSeek模型名称")

    # 高德地图
    amap_api_key: SecretStr = Field(default="", description="高德地图API密钥")

    # 百度语音合成
    baidu_tts_api_key: Optional[SecretStr] = Field(default=None, description="百度TTS API密钥")
    baidu_tts_secret_key: Optional[SecretStr] = Field(default=None, description="百度TTS Secret密钥")

    # 百度搜索
    baidu_api_key: Optional[SecretStr] = Field(default=None, description="百度搜索API密钥")
    baidu_secret_key: Optional[SecretStr] = Field(default=None, description="百度搜索Secret密钥")

    # Google Gemini (main.py中使用)
    google_api_key: Optional[SecretStr] = Field(default=None, description="Google Gemini API密钥")

    # ==================== Redis配置 ====================
    redis_host: str = Field(default="localhost", description="Redis主机")
    redis_port: int = Field(default=6379, description="Redis端口")
    redis_password: Optional[SecretStr] = Field(default=None, description="Redis密码")
    redis_db: int = Field(default=0, description="Redis数据库编号")

    # ==================== 限流配置 ====================
    rate_limit_enabled: bool = Field(default=True, description="是否启用API限流")
    rate_limit_requests: int = Field(default=100, description="每分钟请求数限制")
    rate_limit_period: int = Field(default=60, description="限流时间窗口（秒）")

    # ==================== 日志配置 ====================
    log_level: str = Field(default="INFO", description="日志级别: DEBUG, INFO, WARNING, ERROR")
    log_file: str = Field(default="server.log", description="日志文件路径")
    log_format: str = Field(default="text", description="日志格式: text 或 json")

    # ==================== 验证器和计算属性 ====================

    @validator("secret_key")
    def validate_secret_key(cls, v):
        """验证密钥长度"""
        if v and len(v.get_secret_value()) < 32:
            raise ValueError("secret_key长度至少32字符")
        return v

    @validator("app_env")
    def validate_app_env(cls, v):
        """验证运行环境"""
        allowed_envs = ["development", "testing", "production"]
        if v not in allowed_envs:
            raise ValueError(f"app_env必须是: {', '.join(allowed_envs)}")
        return v

    @property
    def is_development(self) -> bool:
        """是否为开发环境"""
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        """是否为生产环境"""
        return self.app_env == "production"

    @property
    def is_testing(self) -> bool:
        """是否为测试环境"""
        return self.app_env == "testing"

    def get_database_url(self) -> str:
        """获取数据库连接URL"""
        # 如果提供了完整的database_url，优先使用
        if self.database_url and self.database_url.get_secret_value():
            return self.database_url.get_secret_value()

        # 否则使用拆分配置构建
        password = self.mysql_password.get_secret_value() if self.mysql_password else ""
        return f"mysql+pymysql://{self.mysql_user}:{password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4"

    def get_redis_url(self) -> str:
        """获取Redis连接URL"""
        password_part = ""
        if self.redis_password and self.redis_password.get_secret_value():
            password_part = f":{self.redis_password.get_secret_value()}@"

        return f"redis://{password_part}{self.redis_host}:{self.redis_port}/{self.redis_db}"

    def get_allowed_origins(self) -> List[str]:
        """获取允许的CORS源列表"""
        if self.is_development:
            # 开发环境允许本地所有端口
            return list(set(self.allowed_origins + [
                "http://localhost:*",
                "http://127.0.0.1:*",
                "http://0.0.0.0:*"
            ]))
        return self.allowed_origins


# 全局配置实例
settings = Settings()


def init_settings():
    """初始化配置，验证必要配置"""
    errors = []

    # 检查必需配置
    if not settings.deepseek_api_key.get_secret_value():
        errors.append("DEEPSEEK_API_KEY 未配置，请在.env文件中设置")

    if not settings.amap_api_key.get_secret_value():
        errors.append("AMAP_API_KEY 未配置，请在.env文件中设置")

    if not settings.secret_key.get_secret_value():
        errors.append("SECRET_KEY 未配置，建议使用: openssl rand -hex 32 生成")

    if errors:
        error_msg = "\n".join([f"[ERROR] {error}" for error in errors])
        raise ValueError(f"配置验证失败:\n{error_msg}")

    # 警告信息
    warnings = []
    if not settings.api_key.get_secret_value():
        warnings.append("API_KEY 未配置，API将无需认证即可访问（生产环境不安全）")

    if not settings.baidu_tts_api_key:
        warnings.append("BAIDU_TTS_API_KEY 未配置，语音合成功能将不可用")

    if warnings:
        warning_msg = "\n".join([f"[WARN] {warning}" for warning in warnings])
        print(f"配置警告:\n{warning_msg}")

    print(f"[OK] 配置加载成功 - 环境: {settings.app_env}, 应用: {settings.app_name}")

    return settings