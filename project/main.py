import os
import sys
from google import genai
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 从环境变量获取API Key
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    print("错误: GOOGLE_API_KEY 未配置")
    print("请在 .env 文件中设置 GOOGLE_API_KEY 环境变量")
    print("或使用命令: export GOOGLE_API_KEY=your_api_key_here")
    sys.exit(1)


def check_api_key_and_models():
    try:
        # 初始化客户端
        client = genai.Client(api_key=API_KEY)

        # 列出所有可用模型
        print("正在获取可用模型列表...\n")
        models = client.models.list()

        gemini_models = []
        for model in models:
            model_name = model.name
            if "gemini" in model_name.lower():
                gemini_models.append(model_name)

        if not gemini_models:
            print("未找到任何 Gemini 模型，可能是 API Key 无效或未启用 Generative Language API。")
            return

        # 分类显示模型
        free_models = []
        preview_models = []
        for m in gemini_models:
            if "preview" in m.lower():
                preview_models.append(m)
            else:
                free_models.append(m)

        print("✅ 当前 API Key 可调用的 Gemini 模型：")
        print("\n1. 稳定版（通常免费层可用）：")
        for m in free_models:
            print(f"   - {m}")

        print("\n2. 预览版（通常需要付费层）：")
        if preview_models:
            for m in preview_models:
                print(f"   - {m}")
        else:
            print("   - 无预览版模型可用（可能是免费层限制）")

        # 尝试调用 3.1 预览版来验证付费状态
        print("\n--- 验证付费层级 ---")
        test_model = "gemini-3.1-pro-preview"
        try:
            response = client.models.generate_content(
                model=test_model,
                contents="Hello, test"
            )
            print(f"✅ 可以调用 {test_model}，你的 API Key 处于**付费层级**。")
        except Exception as e:
            if "403" in str(e) or "permissionDenied" in str(e):
                print(f"❌ 无法调用 {test_model}，你的 API Key 处于**免费层级**。")
            else:
                print(f"⚠️  调用 {test_model} 时出错：{str(e)}")

    except Exception as e:
        print(f"❌ 初始化客户端失败：{str(e)}")


if __name__ == "__main__":
    check_api_key_and_models()