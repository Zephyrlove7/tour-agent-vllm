"""测试RAG服务"""
import sys
sys.path.append('.')
import logging

logging.basicConfig(level=logging.DEBUG)

print("测试RAG服务...")

try:
    from services.rag_service import RAGService

    rag = RAGService()
    print("[OK] RAGService初始化成功")

    # 测试检索
    question = "故宫门票多少钱？"
    city = "beijing"

    print(f"测试检索: 城市={city}, 问题='{question}'")

    context = rag.retrieve(city, question, k=3)
    print(f"检索结果: {context[:200]}...")

    # 测试数据库检索
    from services.city_db_service import CityDBService
    db_service = CityDBService()
    print("[OK] CityDBService初始化成功")

    db_results = db_service.search_spots(city, question, limit=2)
    print(f"数据库搜索结果数量: {len(db_results)}")
    for spot in db_results:
        print(f"  - {spot['spot_name']}")

    print("[OK] RAG测试完成")

except Exception as e:
    print(f"[ERROR] RAG测试失败: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()