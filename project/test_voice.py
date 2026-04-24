"""
语音功能测试脚本
测试百度TTS语音合成服务和API端点
"""

import asyncio
import os
import sys
import requests
import time
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 测试配置
BASE_URL = "http://127.0.0.1:8080"
TEST_TEXT = "欢迎使用旅游智能体系统，语音功能测试成功！"
TEST_AGENT_ID = "agent_beijing"

async def test_voice_service_direct():
    """直接测试VoiceService类"""
    print("=== 测试1: 直接测试VoiceService类 ===")
    try:
        # 导入语音服务
        from services.voice_service import VoiceService

        print("初始化语音服务...")
        voice_service = VoiceService()

        # 检查API密钥配置
        if not voice_service.api_key:
            print("警告: BAIDU_TTS_API_KEY 未配置，语音合成功能将不可用")
            print("请在.env文件中设置BAIDU_TTS_API_KEY和BAIDU_TTS_SECRET_KEY")
            return False

        print(f"API密钥已配置: {voice_service.api_key[:10]}...")

        # 测试获取访问令牌
        print("获取百度TTS访问令牌...")
        token = await voice_service.get_access_token()
        if not token:
            print("错误: 无法获取访问令牌，请检查API密钥")
            return False
        print(f"访问令牌获取成功: {token[:20]}...")

        # 测试文本转语音
        print(f"合成语音文本: '{TEST_TEXT}'")
        print(f"使用智能体: {TEST_AGENT_ID}")

        start_time = time.time()
        audio_url = await voice_service.text_to_speech(
            text=TEST_TEXT,
            agent_id=TEST_AGENT_ID,
            speed=5,
            pitch=5,
            volume=5,
            person=0
        )
        end_time = time.time()

        if audio_url:
            print(f"[OK] 语音合成成功! (耗时: {end_time - start_time:.2f}秒)")
            print(f"音频URL: {audio_url}")

            # 检查音频文件是否存在
            cache_key = voice_service._get_cache_key(TEST_TEXT, TEST_AGENT_ID, 5, 5)
            cache_path = voice_service._get_cache_path(cache_key)
            if cache_path.exists():
                file_size = cache_path.stat().st_size
                print(f"[OK] 音频文件已缓存: {cache_path} ({file_size}字节)")
            else:
                print("[WARN] 音频文件未找到，但URL已返回")

            return True
        else:
            print("[FAIL] 语音合成失败，返回None")
            return False

    except ImportError as e:
        print(f"[FAIL] 导入模块失败: {e}")
        print("请确保在项目根目录运行，且依赖已安装")
        return False
    except Exception as e:
        print(f"[FAIL] 测试过程中发生异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_voice_api():
    """测试语音合成API端点"""
    print("\n=== 测试2: 测试语音合成API端点 ===")

    # 首先检查服务器是否运行
    try:
        health_response = requests.get(f"{BASE_URL}/health", timeout=5)
        if health_response.status_code != 200:
            print(f"[FAIL] 服务器健康检查失败: {health_response.status_code}")
            print("请确保服务器正在运行: python app.py")
            return False
        print("[OK] 服务器运行正常")
    except requests.exceptions.ConnectionError:
        print("[FAIL] 无法连接到服务器，请确保服务器正在运行: python app.py")
        return False

    # 测试语音合成端点
    print(f"调用语音合成API: {BASE_URL}/api/voice/synthesize")
    print(f"文本: '{TEST_TEXT}'")
    print(f"智能体ID: {TEST_AGENT_ID}")

    payload = {
        "text": TEST_TEXT,
        "agent_id": TEST_AGENT_ID,
        "speed": 5,
        "pitch": 5,
        "volume": 5
    }

    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/api/voice/synthesize",
            json=payload,
            timeout=30  # TTS可能需要更长时间
        )
        end_time = time.time()

        print(f"响应状态码: {response.status_code} (耗时: {end_time - start_time:.2f}秒)")

        if response.status_code == 200:
            data = response.json()
            audio_url = data.get("audio_url")
            if audio_url:
                print(f"[OK] API语音合成成功!")
                print(f"音频URL: {audio_url}")

                # 尝试访问音频文件
                full_url = f"{BASE_URL}{audio_url}"
                print(f"尝试获取音频文件: {full_url}")

                audio_response = requests.get(full_url, timeout=10)
                if audio_response.status_code == 200:
                    content_type = audio_response.headers.get('Content-Type', '')
                    content_length = len(audio_response.content)
                    print(f"[OK] 音频文件可访问: {content_type}, {content_length}字节")

                    # 保存测试音频文件供手动检查
                    test_audio_path = project_root / "test_audio.mp3"
                    with open(test_audio_path, "wb") as f:
                        f.write(audio_response.content)
                    print(f"[OK] 测试音频已保存到: {test_audio_path}")

                    return True
                else:
                    print(f"[WARN] 音频文件访问失败: {audio_response.status_code}")
                    print("这可能是因为静态文件服务未正确配置")
                    return False
            else:
                print(f"[FAIL] API返回中没有audio_url字段: {data}")
                return False
        else:
            print(f"[FAIL] API请求失败: {response.status_code}")
            print(f"错误详情: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print("[FAIL] API请求超时，TTS服务可能响应缓慢")
        return False
    except Exception as e:
        print(f"[FAIL] API测试过程中发生异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_frontend_voice_config():
    """检查前端语音配置"""
    print("\n=== 测试3: 检查前端语音配置 ===")

    voice_js_path = project_root.parent / "web" / "voice.js"
    if not voice_js_path.exists():
        print(f"[FAIL] 前端语音文件不存在: {voice_js_path}")
        return False

    print(f"[OK] 前端语音文件存在: {voice_js_path}")

    # 检查API基础URL配置
    try:
        with open(voice_js_path, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'API_BASE' in content:
            print("[OK] voice.js 中包含API_BASE配置")
            # 提取API_BASE值
            import re
            match = re.search(r"API_BASE:\s*['\"]([^'\"]+)['\"]", content)
            if match:
                api_base = match.group(1)
                print(f"  API_BASE配置为: {api_base}")
                if api_base == "http://localhost:8080":
                    print("  [OK] API_BASE与后端端口匹配")
                else:
                    print(f"  [WARN] API_BASE可能不匹配后端端口(8080)")
            else:
                print("  [WARN] 无法解析API_BASE值")
        else:
            print("[WARN] voice.js 中未找到API_BASE配置")

        # 检查关键函数
        required_functions = ['play', 'synthesize', 'synthesizeAndPlay']
        missing_funcs = []
        for func in required_functions:
            if func not in content:
                missing_funcs.append(func)

        if missing_funcs:
            print(f"[WARN] 缺少关键函数: {missing_funcs}")
        else:
            print("[OK] 所有关键函数都存在")

        return True

    except Exception as e:
        print(f"[FAIL] 检查前端配置时发生异常: {e}")
        return False

def test_audio_cache():
    """测试音频缓存功能"""
    print("\n=== 测试4: 测试音频缓存功能 ===")

    cache_dir = project_root / "audio_cache"
    if not cache_dir.exists():
        print(f"[FAIL] 音频缓存目录不存在: {cache_dir}")
        print("首次运行语音服务时会自动创建")
        return False

    print(f"[OK] 音频缓存目录存在: {cache_dir}")

    # 列出缓存文件
    mp3_files = list(cache_dir.glob("*.mp3"))
    print(f"缓存中的MP3文件数量: {len(mp3_files)}")

    if mp3_files:
        print("缓存文件示例:")
        for i, mp3_file in enumerate(mp3_files[:3]):
            file_size = mp3_file.stat().st_size
            mtime = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mp3_file.stat().st_mtime))
            print(f"  {i+1}. {mp3_file.name} ({file_size}字节, 修改时间: {mtime})")
        if len(mp3_files) > 3:
            print(f"  ... 还有 {len(mp3_files) - 3} 个文件")

        # 检查文件是否可读
        try:
            with open(mp3_files[0], 'rb') as f:
                header = f.read(4)
                if header.startswith(b'ID3') or header.startswith(b'\xff\xfb'):
                    print(f"[OK] 缓存文件格式正确 (MP3)")
                else:
                    print(f"[WARN] 缓存文件可能不是有效的MP3文件")
        except Exception as e:
            print(f"[FAIL] 无法读取缓存文件: {e}")
    else:
        print("[INFO] 缓存目录为空，语音服务尚未生成缓存文件")

    return True

async def main():
    """主测试函数"""
    print("=" * 60)
    print("语音功能测试脚本")
    print("=" * 60)

    # 检查环境变量
    print("\n检查环境变量配置...")
    from dotenv import load_dotenv
    load_dotenv(project_root / ".env")

    baidu_api_key = os.getenv("BAIDU_TTS_API_KEY")
    baidu_secret_key = os.getenv("BAIDU_TTS_SECRET_KEY")

    if baidu_api_key and baidu_api_key != "your_baidu_tts_api_key_here":
        print(f"[OK] BAIDU_TTS_API_KEY 已配置: {baidu_api_key[:10]}...")
    else:
        print("[WARN] BAIDU_TTS_API_KEY 未配置或为默认值")

    if baidu_secret_key and baidu_secret_key != "your_baidu_tts_secret_key_here":
        print(f"[OK] BAIDU_TTS_SECRET_KEY 已配置: {baidu_secret_key[:10]}...")
    else:
        print("[WARN] BAIDU_TTS_SECRET_KEY 未配置或为默认值")

    # 运行测试
    tests_passed = 0
    tests_total = 4

    # 测试1: 直接测试VoiceService
    if await test_voice_service_direct():
        tests_passed += 1

    # 测试2: 测试API端点
    if test_voice_api():
        tests_passed += 1

    # 测试3: 检查前端配置
    if test_frontend_voice_config():
        tests_passed += 1

    # 测试4: 测试音频缓存
    if test_audio_cache():
        tests_passed += 1

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"通过测试: {tests_passed}/{tests_total}")

    if tests_passed == tests_total:
        print("[OK] 所有测试通过! 语音功能正常工作")
        return True
    elif tests_passed >= tests_total // 2:
        print("[WARN] 部分测试通过，语音功能可能存在一些问题")
        print("建议检查:")
        print("1. 百度TTS API密钥是否正确")
        print("2. 服务器是否正在运行 (python app.py)")
        print("3. 网络连接是否正常")
        return False
    else:
        print("[FAIL] 多数测试失败，语音功能可能无法正常工作")
        return False

if __name__ == "__main__":
    # 运行异步主函数
    if sys.version_info >= (3, 7):
        success = asyncio.run(main())
    else:
        # Python 3.6兼容
        loop = asyncio.get_event_loop()
        success = loop.run_until_complete(main())

    sys.exit(0 if success else 1)