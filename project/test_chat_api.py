#!/usr/bin/env python
"""测试/chat端点API"""
import requests
import json
import sys

def test_chat_endpoint():
    url = "http://localhost:8081/chat"
    headers = {"Content-Type": "application/json"}

    # 测试数据
    data = {
        "question": "北京有什么好玩的",
        "agent_id": "agent_beijing",
        "use_search": False,
        "session_id": "test123"
    }

    print(f"测试URL: {url}")
    print(f"请求数据: {json.dumps(data, ensure_ascii=False, indent=2)}")

    try:
        response = requests.post(url, json=data, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")

        if response.status_code == 200:
            result = response.json()
            print(f"成功响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
        else:
            print(f"错误响应: {response.text}")
            # 尝试获取更多错误信息
            try:
                error_detail = response.json()
                print(f"错误详情: {json.dumps(error_detail, ensure_ascii=False, indent=2)}")
            except:
                pass

    except requests.exceptions.ConnectionError as e:
        print(f"连接错误: {e}")
        print("请确保服务器正在运行在 http://localhost:8081")
    except requests.exceptions.Timeout as e:
        print(f"请求超时: {e}")
    except Exception as e:
        print(f"其他错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_chat_endpoint()