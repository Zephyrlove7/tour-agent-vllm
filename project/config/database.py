import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 导入配置
from config.settings import settings

# Python 3.14与SQLAlchemy/Pydantic v1不兼容
if sys.version_info >= (3, 14):
    print("=" * 60)
    print("错误: Python 3.14+ 与 SQLAlchemy v1 / Pydantic v1 不兼容")
    print("=" * 60)
    print("当前Python版本:", sys.version)
    print("\n解决方案:")
    print("1. 使用 Python 3.11 运行项目（推荐）")
    print("2. 创建 Python 3.11 虚拟环境后运行")
    print("=" * 60)
    sys.exit(1)

# 从配置获取数据库连接URL
SQLALCHEMY_DATABASE_URL = settings.get_database_url()

# 创建数据库引擎，配置连接池
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    pool_recycle=settings.db_pool_recycle,
    echo=settings.debug  # 调试模式下输出SQL语句
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)