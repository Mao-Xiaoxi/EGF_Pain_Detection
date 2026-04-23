import psycopg2
from psycopg2 import pool
from typing import Optional, List, Dict, Any


# ===================== 数据库配置 =====================
DB_CONFIG = {
    "database": "EGF_system",
    "user": "postgres",
    "password": "030706",
    "host": "127.0.0.1",
    "port": "5432"
}


class PostgreSQLBase:
    """PostgreSQL 数据库操作基类，封装通用增删改查"""
    _connection_pool: Optional[pool.SimpleConnectionPool] = None

    def __init__(self):
        self.conn = None
        self.cursor = None

    @classmethod
    def init_pool(cls, minconn: int = 1, maxconn: int = 10):
        """初始化连接池（工程化推荐，提升性能）"""
        if not cls._connection_pool:
            cls._connection_pool = pool.SimpleConnectionPool(
                minconn=minconn,
                maxconn=maxconn,
                **DB_CONFIG
            )

    def get_connection(self):
        """获取数据库连接"""
        if self._connection_pool:
            self.conn = self._connection_pool.getconn()
        else:
            self.conn = psycopg2.connect(**DB_CONFIG)
        self.cursor = self.conn.cursor()

    def close_connection(self):
        """关闭连接/释放连接池"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            if self._connection_pool:
                self._connection_pool.putconn(self.conn)
            else:
                self.conn.close()

    # ===================== 核心：通用增删改查方法 =====================
    def execute(self, sql: str, params: tuple = ()) -> int:
        """
        执行 增/删/改 语句（INSERT/UPDATE/DELETE）
        :param sql: SQL语句
        :param params: 参数元组
        :return: 受影响行数
        """
        try:
            self.cursor.execute(sql, params)
            self.conn.commit()
            return self.cursor.rowcount
        except Exception as e:
            self.conn.rollback()
            raise Exception(f"执行SQL失败：{str(e)}")

    def query_one(self, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        """查询单条数据，返回字典"""
        self.cursor.execute(sql, params)
        # 获取列名
        columns = [desc[0] for desc in self.cursor.description]
        result = self.cursor.fetchone()
        return dict(zip(columns, result)) if result else None

    def query_all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """查询多条数据，返回字典列表"""
        self.cursor.execute(sql, params)
        columns = [desc[0] for desc in self.cursor.description]
        result = self.cursor.fetchall()
        return [dict(zip(columns, row)) for row in result] if result else []

    # ===================== 上下文管理器（推荐使用） =====================
    def __enter__(self):
        self.get_connection()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_connection()

# 初始化连接池（项目启动时执行一次）
PostgreSQLBase.init_pool()

# 导出实例，方便其他文件直接导入使用
db = PostgreSQLBase()


