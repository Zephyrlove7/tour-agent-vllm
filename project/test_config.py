#!/usr/bin/env python
"""
配置系统测试脚本
验证配置加载和环境变量读取
"""

import sys
import os

# 添加当前目录到路径
sys.path.append('.')

def test_config_loading():
    """测试配置加载"""
    print("=== 测试配置系统 ===")

    try:
        from config.settings import settings

        print("✅ 配置模块导入成功")
        print(f"应用名称: {settings.app_name}")
        print(f"运行环境: {settings.app_env}")
        print(f"调试模式: {settings.debug}")

        # 测试必需配置
        print("\n=== 必需配置检查 ===")

        deepseek_key = settings.deepseek_api_key.get_secret_value()
        if deepseek_key:
            print(f"✅ DeepSeek API密钥: 已配置 ({'*' * min(len(deepseek_key), 8)}...)")
        else:
            print("❌ DeepSeek API密钥: 未配置")

        amap_key = settings.amap_api_key.get_secret_value()
        if amap_key:
            print(f"✅ 高德地图API密钥: 已配置 ({'*' * min(len(amap_key), 8)}...)")
        else:
            print("❌ 高德地图API密钥: 未配置")

        # 测试数据库URL
        print(f"\n=== 数据库配置 ===")
        db_url = settings.get_database_url()
        print(f"数据库URL: {db_url[:50]}...")

        # 测试可选配置
        print("\n=== 可选配置检查 ===")

        if settings.baidu_tts_api_key and settings.baidu_tts_api_key.get_secret_value():
            print("✅ 百度TTS: 已配置")
        else:
            print("⚠️  百度TTS: 未配置（语音功能受限）")

        if settings.baidu_api_key and settings.baidu_api_key.get_secret_value():
            print("✅ 百度搜索: 已配置")
        else:
            print("⚠️  百度搜索: 未配置（实时搜索受限）")

        # 测试API密钥
        api_key = settings.api_key.get_secret_value()
        if api_key:
            print(f"✅ API认证密钥: 已配置 ({'*' * min(len(api_key), 8)}...)")
        else:
            print("⚠️  API认证密钥: 未配置（API无需认证）")

        # 测试CORS配置
        print(f"\n=== CORS配置 ===")
        origins = settings.get_allowed_origins()
        print(f"允许的源: {origins}")

        print("\n=== 配置测试完成 ===")
        return True

    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_service_configs():
    """测试服务配置"""
    print("\n=== 测试服务配置 ===")

    try:
        # 测试地图服务
        from services.map_service import AmapService
        map_service = AmapService()
        print("✅ 地图服务初始化成功")

        # 测试语音服务
        from services.voice_service import VoiceService
        voice_service = VoiceService()
        print("✅ 语音服务初始化成功")

        # 测试搜索服务
        from services.search_service import SearchService
        search_service = SearchService()
        print("✅ 搜索服务初始化成功")

        # 测试RAG服务
        from services.rag_service import RAGService
        rag_service = RAGService()
        print("✅ RAG服务初始化成功")

        return True

    except Exception as e:
        print(f"❌ 服务配置测试失败: {e}")
        return False

if __name__ == "__main__":
    print("开始配置系统测试...")
    print(f"当前工作目录: {os.getcwd()}")
    print(f"Python路径: {sys.executable}")

    # 检查.env文件
    env_file = ".env"
    if os.path.exists(env_file):
        print(f"✅ 找到环境文件: {env_file}")
    else:
        print(f"⚠️  未找到环境文件: {env_file}，使用默认配置")

    success = test_config_loading()

    if success:
        success = test_service_configs()

    if success:
        print("\n🎉 所有配置测试通过！")
        sys.exit(0)
    else:
        print("\n💥 配置测试失败，请检查错误")
        sys.exit(1)