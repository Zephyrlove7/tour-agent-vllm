"""测试数据库连接"""
import sys
sys.path.append('.')

from config.database import SessionLocal, engine
from models.city_models import create_city_model

print("测试数据库连接...")

try:
    # 测试连接
    with engine.connect() as conn:
        print("[OK] 数据库连接成功")

    # 测试会话
    db = SessionLocal()
    print("[OK] Session创建成功")

    # 测试查询
    BeijingModel = create_city_model('beijing')
    count = db.query(BeijingModel).count()
    print(f"[OK] 北京景点表查询成功，记录数: {count}")

    # 查询前3条记录
    spots = db.query(BeijingModel).limit(3).all()
    for spot in spots:
        print(f"  - {spot.spot_name}: {spot.description[:50]}...")

    db.close()
    print("[OK] 数据库测试完成")

except Exception as e:
    print(f"[ERROR] 数据库错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()