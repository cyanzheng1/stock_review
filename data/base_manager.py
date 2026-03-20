"""
基础管理器类
提供事务支持和数据库连接管理
"""

import sqlite3
from typing import Any, Callable, Optional
from .database import Database

class BaseManager:
    """基础管理器类"""
    
    def __init__(self, database: Database):
        """初始化管理器"""
        self.db = database
    
    def execute_in_transaction(self, func: Callable, *args, **kwargs) -> Any:
        """
        在事务中执行函数
        
        Args:
            func: 要执行的函数，第一个参数必须是数据库连接
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            函数执行结果
            
        Raises:
            sqlite3.Error: 数据库错误
            Exception: 其他错误
        """
        conn = self.db.get_connection()
        try:
            result = func(conn, *args, **kwargs)
            conn.commit()
            return result
        except sqlite3.Error as e:
            conn.rollback()
            # 重新抛出数据库错误
            raise sqlite3.Error(f"数据库事务失败: {e}") from e
        except Exception as e:
            conn.rollback()
            # 重新抛出其他错误
            raise Exception(f"事务执行失败: {e}") from e
        finally:
            conn.close()
    
    def execute_query(self, query: str, params: tuple = (), fetch: bool = True) -> Any:
        """
        执行查询（非事务模式）
        
        Args:
            query: SQL查询语句
            params: 查询参数
            fetch: 是否获取结果
            
        Returns:
            查询结果
        """
        return self.db.execute_query(query, params, fetch)
    
    def execute_many(self, query: str, params_list: list) -> int:
        """
        批量执行查询
        
        Args:
            query: SQL查询语句
            params_list: 参数列表
            
        Returns:
            影响的行数
        """
        return self.db.execute_many(query, params_list)
    
    def _validate_required_fields(self, data: dict, required_fields: list) -> None:
        """
        验证必要字段
        
        Args:
            data: 数据字典
            required_fields: 必要字段列表
            
        Raises:
            ValueError: 缺少必要字段
        """
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            raise ValueError(f"缺少必要字段: {', '.join(missing_fields)}")
    
    def _normalize_stock_code(self, stock_code: str) -> str:
        """
        标准化股票代码
        
        Args:
            stock_code: 原始股票代码
            
        Returns:
            标准化后的股票代码
        """
        if not stock_code:
            return stock_code
        
        stock_code = str(stock_code).strip()
        if stock_code.isdigit() and len(stock_code) <= 6:
            stock_code = stock_code.zfill(6)
        return stock_code
    
    def _get_last_insert_id(self, conn: sqlite3.Connection) -> int:
        """
        获取最后插入的ID
        
        Args:
            conn: 数据库连接
            
        Returns:
            最后插入的ID
        """
        cursor = conn.cursor()
        cursor.execute("SELECT last_insert_rowid()")
        return cursor.fetchone()[0]
