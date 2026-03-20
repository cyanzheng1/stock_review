"""
数据库配置
"""

from .table_schemas import TABLE_SCHEMAS, TABLE_INDEXES, TABLE_TRIGGERS

class DatabaseConfig:
    """数据库配置类"""
    
    DEFAULT_DB_PATH = "./db/stock_review.db"
    
    @classmethod
    def get_table_schema(cls, table_name: str) -> str:
        """获取表结构SQL"""
        return TABLE_SCHEMAS.get(table_name, '')
    
    @classmethod
    def get_table_indexes(cls, table_name: str) -> list:
        """获取表索引SQL列表"""
        return TABLE_INDEXES.get(table_name, [])
    
    @classmethod
    def get_table_trigger(cls, table_name: str) -> str:
        """获取表触发器SQL"""
        return TABLE_TRIGGERS.get(table_name, '')
    
    @classmethod
    def get_all_tables(cls) -> list:
        """获取所有表名"""
        return list(TABLE_SCHEMAS.keys())
    
    @classmethod
    def validate_table_name(cls, table_name: str) -> bool:
        """验证表名是否有效"""
        return table_name in TABLE_SCHEMAS
