#!/usr/bin/env python
"""测试LLM初始化"""
import sys
import os

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    print("1. 测试配置加载...")
    from config.settings import init_settings
    init_settings()
    print("配置加载成功")

    print("\n2. 测试DeepSeek API密钥...")
    from config.settings import settings
    api_key = settings.deepseek_api_key.get_secret_value()
    if api_key:
        print(f"DeepSeek API密钥已配置: {api_key[:10]}...")
    else:
        print("错误: DeepSeek API密钥未配置")
        sys.exit(1)

    print(f"API基础URL: {settings.deepseek_api_base}")
    print(f"模型: {settings.deepseek_model}")

    print("\n3. 测试LLM初始化...")
    try:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            api_key=api_key,
            base_url=settings.deepseek_api_base,
            model=settings.deepseek_model,
            temperature=0.6,
            timeout=30
        )
        print("ChatOpenAI初始化成功")

        # 简单测试LLM连接
        print("\n4. 测试LLM连接...")
        test_response = llm.invoke("你好，测试一下连接")
        print(f"测试响应: {test_response.content}")
        print("LLM连接测试成功!")

    except ImportError as e:
        print(f"导入错误: {e}")
        print("请安装依赖: pip install langchain-openai")
    except Exception as e:
        print(f"LLM初始化失败: {e}")
        import traceback
        traceback.print_exc()

except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)