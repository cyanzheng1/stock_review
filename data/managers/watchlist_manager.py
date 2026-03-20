"""
观察池管理器
"""

import sqlite3
from typing import Dict, Any, Optional, List
import pandas as pd
from datetime import date
from ..base_manager import BaseManager
from ..data_processor import DataProcessor

class WatchlistManager(BaseManager):
    """观察池管理器"""

    def __init__(self, database):
        super().__init__(database)
        self.data_processor = DataProcessor()

    def add(self, stock_code: str, stock_name: str, reason: str = "", notes: str = "") -> bool:
        """
        添加股票到观察池

        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            reason: 添加原因
            notes: 备注

        Returns:
            是否添加成功
        """
        # 清理输入数据
        stock_code = self.data_processor.clean_input(stock_code)
        stock_name = self.data_processor.clean_input(stock_name)
        reason = self.data_processor.clean_input(reason)
        notes = self.data_processor.clean_input(notes)

        # 标准化股票代码
        stock_code = self._normalize_stock_code(stock_code)

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()

            try:
                cursor.execute('''
                    INSERT INTO watchlist 
                    (stock_code, stock_name, added_date, reason, status, notes)
                    VALUES (?, ?, ?, ?, 'active', ?)
                ''', (
                    stock_code,
                    stock_name,
                    date.today().isoformat(),
                    reason,
                    notes
                ))
                return True

            except sqlite3.IntegrityError:
                # 股票已存在，更新信息
                cursor.execute('''
                    UPDATE watchlist 
                    SET stock_name = ?, reason = ?, notes = ?, status = 'active', added_date = ?
                    WHERE stock_code = ?
                ''', (
                    stock_name,
                    reason,
                    notes,
                    date.today().isoformat(),
                    stock_code
                ))
                return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"已添加 {stock_code} {stock_name} 到观察池")
            return success

        except Exception as e:
            print(f"添加观察池失败: {e}")
            return False

    def move_to_historical(self, stock_code: str) -> bool:
        """
        将股票移到历史观察池

        Args:
            stock_code: 股票代码

        Returns:
            是否移动成功
        """
        stock_code = self.data_processor.clean_input(stock_code)
        stock_code = self._normalize_stock_code(stock_code)

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE watchlist SET status = 'historical' WHERE stock_code = ?
            ''', (stock_code,))
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"已将 {stock_code} 移到历史观察池")
            else:
                print(f"未找到股票 {stock_code}")
            return success

        except Exception as e:
            print(f"移动观察池失败: {e}")
            return False

    def move_to_active(self, stock_code: str) -> bool:
        """
        将股票移到活跃观察池

        Args:
            stock_code: 股票代码

        Returns:
            是否移动成功
        """
        stock_code = self.data_processor.clean_input(stock_code)
        stock_code = self._normalize_stock_code(stock_code)

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE watchlist SET status = 'active' WHERE stock_code = ?
            ''', (stock_code,))
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"已将 {stock_code} 移到活跃观察池")
            else:
                print(f"未找到股票 {stock_code}")
            return success

        except Exception as e:
            print(f"移动观察池失败: {e}")
            return False

    def get(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """
        获取单只股票信息

        Args:
            stock_code: 股票代码

        Returns:
            股票信息字典，如果不存在则返回None
        """
        stock_code = self.data_processor.clean_input(stock_code)
        stock_code = self._normalize_stock_code(stock_code)

        query = "SELECT * FROM watchlist WHERE stock_code = ?"
        result = self.execute_query(query, (stock_code,), fetch=True)

        if result:
            columns = ['id', 'stock_code', 'stock_name', 'added_date', 'reason',
                      'status', 'notes', 'created_at', 'updated_at']
            return dict(zip(columns, result[0]))
        return None

    def get_all(self, status: str = None, limit: int = 100) -> pd.DataFrame:
        """
        获取观察池列表

        Args:
            status: 状态筛选 ('active', 'historical', None表示全部)
            limit: 返回条数限制

        Returns:
            观察池DataFrame
        """
        conn = self.db.get_connection()
        try:
            if status:
                query = "SELECT * FROM watchlist WHERE status = ? ORDER BY added_date DESC LIMIT ?"
                df = pd.read_sql_query(query, conn, params=(status, limit))
            else:
                query = "SELECT * FROM watchlist ORDER BY added_date DESC LIMIT ?"
                df = pd.read_sql_query(query, conn, params=(limit,))
            return df
        finally:
            conn.close()

    def get_active(self) -> pd.DataFrame:
        """
        获取活跃观察池

        Returns:
            活跃观察池DataFrame
        """
        return self.get_all(status='active')

    def get_historical(self) -> pd.DataFrame:
        """
        获取历史观察池

        Returns:
            历史观察池DataFrame
        """
        return self.get_all(status='historical')

    def update(self, stock_code: str, update_data: Dict[str, Any]) -> bool:
        """
        更新观察池信息

        Args:
            stock_code: 股票代码
            update_data: 要更新的数据字典

        Returns:
            是否更新成功
        """
        if not update_data:
            print("更新数据为空")
            return False

        stock_code = self.data_processor.clean_input(stock_code)
        stock_code = self._normalize_stock_code(stock_code)

        # 允许更新的字段
        allowed_fields = ['reason', 'notes', 'status']
        update_fields = []
        update_values = []

        for field, value in update_data.items():
            if field in allowed_fields:
                # 清理输入值
                cleaned_value = self.data_processor.clean_input(value)
                update_fields.append(f"{field} = ?")
                update_values.append(cleaned_value)
            else:
                print(f"警告: 字段 '{field}' 不允许更新，已跳过")

        if not update_fields:
            print("没有有效的字段需要更新")
            return False

        update_values.append(stock_code)
        update_query = f"UPDATE watchlist SET {', '.join(update_fields)} WHERE stock_code = ?"

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(update_query, update_values)
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功更新观察池股票 {stock_code}")
            else:
                print(f"未找到观察池股票 {stock_code}")
            return success

        except Exception as e:
            print(f"更新观察池失败: {e}")
            return False

    def delete(self, stock_code: str) -> bool:
        """
        从观察池删除股票

        Args:
            stock_code: 股票代码

        Returns:
            是否删除成功
        """
        stock_code = self.data_processor.clean_input(stock_code)
        stock_code = self._normalize_stock_code(stock_code)

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM watchlist WHERE stock_code = ?", (stock_code,))
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功从观察池删除股票 {stock_code}")
            else:
                print(f"未找到观察池股票 {stock_code}")
            return success

        except Exception as e:
            print(f"删除观察池失败: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """
        获取观察池统计信息

        Returns:
            统计信息字典
        """
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()

            # 总股票数
            cursor.execute("SELECT COUNT(*) FROM watchlist")
            total_count = cursor.fetchone()[0]

            # 活跃股票数
            cursor.execute("SELECT COUNT(*) FROM watchlist WHERE status = 'active'")
            active_count = cursor.fetchone()[0]

            # 历史股票数
            cursor.execute("SELECT COUNT(*) FROM watchlist WHERE status = 'historical'")
            historical_count = cursor.fetchone()[0]

            return {
                'total_count': total_count,
                'active_count': active_count,
                'historical_count': historical_count
            }
        finally:
            conn.close()
