"""
数据库配置模块
"""

from .table_schemas import TABLE_SCHEMAS, TABLE_INDEXES, TABLE_TRIGGERS
from .database_config import DatabaseConfig

__all__ = [
    'TABLE_SCHEMAS',
    'TABLE_INDEXES', 
    'TABLE_TRIGGERS',
    'DatabaseConfig'
]
