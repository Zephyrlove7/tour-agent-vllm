import requests
import json
import time

# 你的本地 FastAPI 服务器地址（默认端口8080）
BASE_URL = "http://127.0.0.1:8080"


def test_health():
    print("---  测试 1: 系统健康检查 ---")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print(" 服务器运行正常!")
            print("返回数据:", response.json())
        else:
            print(f" 请求失败，状态码: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print(" 连接服务器失败！请确认你的 main.py 服务器已经启动 (运行 python main.py)")


def test_get_agents():
    print("\n---  测试 2: 获取数字人导游列表 ---")
    try:
        response = requests.get(f"{BASE_URL}/agents")
        if response.status_code == 200:
            agents = response.json().get("agents", [])
            print(f" 成功获取到 {len(agents)} 个导游信息:")
            # 只打印前3个展示一下
            for agent in agents[:3]:
                print(f"  - 城市: {agent['city']} | ID: {agent['agent_id']} | 名字: {agent['name']} ({agent['role']})")
            if len(agents) > 3:
                print("  - ... (省略其余)")
        else:
            print(f" 请求失败，状态码: {response.status_code}")
    except Exception as e:
        print(f" 请求失败: {e}")


def test_chat():
    print("\n---  测试 3: 测试核心对话功能 (连接大模型+数据库) ---")
    payload = {
        "question": "故宫门票多少钱？要提前买吗？",
        "agent_id": "agent_beijing",
        "use_search": False
    }

    print(f" 游客问: {payload['question']} (呼叫对象: {payload['agent_id']})")
    print(" 正在等待大模型思考和回复 (这可能需要几秒钟)...")

    try:
        start_time = time.time()
        # 调用后端的 /chat 接口
        response = requests.post(f"{BASE_URL}/chat", json=payload)
        end_time = time.time()

        if response.status_code == 200:
            data = response.json()
            print(f" 对话成功! (耗时: {end_time - start_time:.2f}秒)")
            print("\n 【京格格的回复】:\n" + "=" * 40)
            print(data.get('reply', '（大模型返回为空）'))
            print("=" * 40)
            print("\n 【底层RAG命中的数据库资料】:")
            print(data.get('context', '无资料'))
        else:
            print(f" 对话失败，状态码: {response.status_code}")
            print("错误详情:", response.text)
    except Exception as e:
        print(f" 请求失败: {e}")


if __name__ == "__main__":
    print(" 开始自动测试 API 接口...\n")
    test_health()
    test_get_agents()
    test_chat()
    print("\n 全部测试流程完毕！")