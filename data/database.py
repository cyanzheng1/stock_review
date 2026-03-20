"""
数据库连接管理
"""

import sqlite3
from pathlib import Path
from .config.table_schemas import TABLE_SCHEMAS, TABLE_INDEXES

class Database:
    """数据库连接管理类"""
    
    def __init__(self, db_path: str = "./db/stock_review.db"):
        """初始化数据库连接"""
        self.db_path = db_path
        self._ensure_db_directory()
        
    def _ensure_db_directory(self):
        """确保数据库目录存在"""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
        
    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        # 启用外键约束
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    
    def init_database(self):
        """初始化数据库表结构"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # 创建所有表
            for table_name, schema in TABLE_SCHEMAS.items():
                cursor.execute(schema)
                print(f"表 '{table_name}' 创建/检查完成")
            
            # 创建索引
            for table_name, indexes in TABLE_INDEXES.items():
                for index_sql in indexes:
                    cursor.execute(index_sql)
                print(f"表 '{table_name}' 索引创建/检查完成")
            
            conn.commit()
            print(f"数据库初始化完成: {self.db_path}")
            
        except sqlite3.Error as e:
            conn.rollback()
            print(f"数据库初始化失败: {e}")
            raise
            
        finally:
            conn.close()
    
    def execute_query(self, query: str, params: tuple = (), fetch: bool = True):
        """执行查询并返回结果"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(query, params)
            
            if fetch:
                if query.strip().upper().startswith('SELECT'):
                    result = cursor.fetchall()
                else:
                    result = cursor.rowcount
            else:
                result = None
            
            conn.commit()
            return result
            
        except sqlite3.Error as e:
            conn.rollback()
            print(f"数据库查询失败: {e}\n查询: {query}\n参数: {params}")
            raise
            
        finally:
            conn.close()
    
    def execute_many(self, query: str, params_list: list):
        """批量执行查询"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.executemany(query, params_list)
            conn.commit()
            return cursor.rowcount
            
        except sqlite3.Error as e:
            conn.rollback()
            print(f"数据库批量操作失败: {e}\n查询: {query}")
            raise
            
        finally:
            conn.close()
    
    def table_exists(self, table_name: str) -> bool:
        """检查表是否存在"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?", 
                (table_name,)
            )
            return cursor.fetchone() is not None
            
        finally:
            conn.close()